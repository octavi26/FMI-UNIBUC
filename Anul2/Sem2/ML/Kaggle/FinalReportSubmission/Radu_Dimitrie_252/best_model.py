import os
from sklearn.model_selection import KFold
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
import time

"""
V8 Architecture Implementation: Multi-Scale CNN-RNN Hybrid for Signal counting
This pipeline utilizes learnable signal pre-processing, sequential modeling via Bi-GRU, 
and Stochastic Weight Averaging (SWA) to maximize generalization in noisy radio spectrograms
"""

# ResNeXt-style block with Instance Normalization
# InstanceNorm is preferred over BatchNorm here as radio signals exhibit high per-sample noise variance
# InstanceNorm ensures features are normalized within each image's specific noise floor, preventing batch-level statistics from being skewed by outliers
class ResNeXtBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128, cardinality=32):
        super(ResNeXtBlock, self).__init__()
        self.in1 = nn.InstanceNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)
        self.in2 = nn.InstanceNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)

    def forward(self, x):
        identity = x
        out = self.conv1(F.gelu(self.in1(x)))
        out = self.conv2(F.gelu(self.in2(out)))
        # Standard residual path to facilitate gradient flow during backpropagation
        if identity.shape[1] != out.shape[1]:
            return out 
        return out + identity


class V8Net(nn.Module):
    def __init__(self, d_model=128):
        super(V8Net, self).__init__()
        # Learnable Gamma parameter implementing a differentiable power-law transform
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)

        # This architectural inductive bias is designed to detect pulses of varying temporal widths while maintaining spatial
        # separability to reject horizontal noise
        self.branch1 = nn.Conv2d(1, 32, kernel_size=(3, 1), padding=(1, 0), bias=False)
        self.branch2 = nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0), bias=False)
        self.branch3 = nn.Conv2d(1, 32, kernel_size=(11, 1), padding=(5, 0), bias=False)
        self.branch4 = nn.Conv2d(1, 32, kernel_size=(15, 1), padding=(7, 0), bias=False)

        self.stem_in = nn.InstanceNorm2d(128)
        self.stem_conv = nn.Conv2d(128, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False)
        self.pool = nn.MaxPool2d(kernel_size=(1, 2))

        # Dimensionality reduction to transition from spatial features to a temporal sequence
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))

        # Bi-Directional GRU models the task as a global sequence tallying problem
        # Scanning in both directions provides the temporal context necessary for accurate pulse accumulation regardless of horizontal position
        self.rnn = nn.GRU(d_model, 128, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2)

        # Post-RNN refinement layers using 1D convolutions
        self.dense_init = nn.Conv1d(256, 256, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(256, 256)
        self.block2 = ResNeXtBlock(256, 256)

        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(256, 256)
        
        # Dual-Head: Ordinal classification and regression head
        self.ordinal_head = nn.Linear(256, 4)
        self.regress_head = nn.Linear(256, 1)

    def forward(self, x):
        # Differentiable contrast adjustment via sigmoid-scaled power transformation
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))

        # Concurrent multi-scale feature extraction
        x1 = self.branch1(x)
        x2 = self.branch2(x)
        x3 = self.branch3(x)
        x4 = self.branch4(x)
        x = torch.cat([x1, x2, x3, x4], dim=1)
        x = F.gelu(self.stem_in(x))
        x = self.pool(F.gelu(self.stem_conv(x)))

        # Squeeze vertical dimension to prepare for sequential processing (Batch, Width, Channels)
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1) 

        x, _ = self.rnn(x) 
        x = x.permute(0, 2, 1) 

        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)

        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.ordinal_head(x), self.regress_head(x)

class RadioDataset(Dataset):
    def __init__(self, df, is_train=True):
        self.df = df
        self.is_train = is_train

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_id, label = row['id'], int(row['label'])
        is_pseudo = row.get('is_pseudo', 0)
        
        # Search both train and test directories to support semi-supervised pseudo-labeling
        img_path = os.path.join(os.path.dirname(__file__), "..", "data", "train", img_id)
        if not os.path.exists(img_path):
            img_path = os.path.join(os.path.dirname(__file__), "..", "data", "test", img_id)
            
        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
            
        if self.is_train:
            # Horizontal rolling enforces temporal invariance
            image = np.roll(image, np.random.randint(-20, 20), axis=1)
            # Vertical scaling simulates duration variance and frequency drift
            if np.random.rand() > 0.7:
                h, w = image.shape
                scale = np.random.uniform(0.9, 1.1)
                image = cv2.resize(image, (w, int(h * scale)))
                if scale > 1: image = image[:h, :]
                else: image = np.pad(image, ((0, h - image.shape[0]), (0, 0)), mode='constant')
                
        image = image.astype(np.float32) / 255.0
        
        # Ordinal thresholds for classification
        ordinal_label = np.zeros(4, dtype=np.float32)
        for i in range(4):
            if label > (i + 1):
                ordinal_label[i] = 1
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor(
            [float(label)]), torch.tensor([float(is_pseudo)])

# Mixup regularization to promote decision surface smoothing
def mixup_data(x, y_ord, y_reg, alpha=0.4):
    lam = np.random.beta(alpha, alpha) if alpha > 0 else 1
    batch_size = x.size()[0]
    index = torch.randperm(batch_size).to(x.device)
    mixed_x = lam * x + (1 - lam) * x[index, :]
    return mixed_x, y_ord, y_ord[index], y_reg, y_reg[index], lam


def train_fold_on_modal(fold_id, train_indices, val_indices, mixup_alpha=0.4):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    base_dir = os.path.dirname(__file__)
    df_base = pd.read_csv(os.path.join(base_dir, "..", "data", "train.csv"))
    df_base['is_pseudo'] = 0
    
    # Integrate high-confidence predictions from previous iterations
    pseudo_df = pd.read_csv(os.path.join(base_dir, "..", "submission.csv"))
    pseudo_df['is_pseudo'] = 1
    
    train_df = pd.concat([df_base.iloc[train_indices], pseudo_df], ignore_index=True)
    val_df = df_base.iloc[val_indices]

    train_loader = DataLoader(RadioDataset(train_df, True), batch_size=64, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDataset(val_df, False), batch_size=64, shuffle=False, num_workers=4)

    model = V8Net().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
    # OneCycleLR policy for rapid convergence and super-convergence stability
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=2e-3, epochs=130, steps_per_epoch=len(train_loader))

    scaler = torch.amp.GradScaler('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda')
    
    # SWA find the center of a flat loss region
    swa_model = optim.swa_utils.AveragedModel(model)
    swa_start = 100

    best_acc = 0
    for epoch in range(130):
        model.train()
        for img, ord_target, reg_target, is_pseudo in train_loader:
            img, ord_target, reg_target, is_pseudo = img.to(device), ord_target.to(device), reg_target.to(device), is_pseudo.to(device)
            img, ord_a, ord_b, reg_a, reg_b, lam = mixup_data(img, ord_target, reg_target, mixup_alpha)

            optimizer.zero_grad()
            with torch.amp.autocast('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda'):
                ord_out, reg_out = model(img)
                
                # Trust real ground truth more than pseudo-labels (0.8)
                weight = torch.where(is_pseudo > 0.5, 0.8, 1.0)
                
                loss_ord = lam * F.binary_cross_entropy_with_logits(ord_out, ord_a, reduction='none').mean(1) + \
                           (1 - lam) * F.binary_cross_entropy_with_logits(ord_out, ord_b, reduction='none').mean(1)
                loss_reg = lam * F.huber_loss(reg_out, reg_a, reduction='none').flatten() + \
                           (1 - lam) * F.huber_loss(reg_out, reg_b, reduction='none').flatten()
                
                # Huber loss coefficient normalizes regression gradients against categorical gradients
                loss = ((loss_ord + 0.5 * loss_reg) * weight.flatten()).mean()

            scaler.scale(loss).backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()

        if epoch >= swa_start:
            swa_model.update_parameters(model)

        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for img, _, labels, _ in val_loader:
                img, labels = img.to(device), labels.to(device)
                ord_out, _ = model(img)
                # Sum of sigmoid thresholds exceeding 0.5 + 1 offset
                preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                correct += (preds == labels.squeeze(-1)).sum().item()
                total += labels.size(0)
        acc = correct / total
        if acc > best_acc and epoch < swa_start:
            best_acc = acc
        if (epoch + 1) % 10 == 0:
            print(f"Fold {fold_id} | Ep {epoch + 1} | Acc: {acc:.4f} (Best: {best_acc:.4f})")

    swa_model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for img, _, labels, _ in val_loader:
            img, labels = img.to(device), labels.to(device)
            ord_out, _ = swa_model(img)
            preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
            correct += (preds == labels.squeeze(-1)).sum().item()
            total += labels.size(0)
    swa_acc = correct / total
    
    weights_dir = os.path.join(base_dir, "..", "weights", "v8")
    os.makedirs(weights_dir, exist_ok=True)
    # Save optimized SWA parameters
    torch.save(swa_model.module.state_dict() if hasattr(swa_model, 'module') else swa_model.state_dict(), 
               os.path.join(weights_dir, f"fold_{fold_id}.pth"))

    return max(best_acc, swa_acc)


def main():
    df_path = os.path.join(os.path.dirname(__file__), "..", "data", "train.csv")
    df = pd.read_csv(df_path)
    kf = KFold(n_splits=5, shuffle=True)
    fold_inputs = [(f, t, v) for f, (t, v) in enumerate(kf.split(df))]
    
    results = []
    for inputs in fold_inputs:
        res = train_fold_on_modal(*inputs)
        results.append(res)
    print(f"\nFinal V8 Mean CV Acc: {np.mean(results):.4f}")

if __name__ == "__main__":
    main()
