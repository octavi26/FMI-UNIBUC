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
V1 Architecture Implementation: Dense Hybrid 2D-1D CNN for Signal counting
This iteration utilizes a spatial-temporal approach, employing 2D convolutions for frequency extraction followed by a learnable vertical attention mechanism
and a 1D Dense-stack for classification
"""

# 1D Dense Block inspired by the DenseNet architecture
# Utilizes feature concatenation to preserve gradient flow and promote feature reuse across the temporal dimension of the signal sequence
class Dense1DBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128):
        super(Dense1DBlock, self).__init__()
        self.bn1 = nn.BatchNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, bias=False)
        self.bn2 = nn.BatchNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, bias=False)

    def forward(self, x):
        out = self.conv1(F.gelu(self.bn1(x)))
        out = self.conv2(F.gelu(self.bn2(out)))
        # Concatenate original features with new residual features to build complexity
        return torch.cat([x, out], 1)

class DenseHybridNet(nn.Module):
    def __init__(self, num_classes=5):
        super(DenseHybridNet, self).__init__()
        # 2D CNN Stem handles initial frequency-spatial smoothing of the noisy spectrogram
        self.stem2d = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=(7, 3), padding=(3, 1)),
            nn.BatchNorm2d(64), nn.GELU(),
            nn.Conv2d(64, 64, kernel_size=(7, 3), padding=(3, 1)),
            nn.BatchNorm2d(64), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        
        # Learnable Vertical Attention mechanism
        # Instead of generic pooling, this layer computes weights for each height slice 
        # to prioritize signal-rich regions before sequence collapse
        self.v_attn = nn.Sequential(nn.Linear(27, 1), nn.Sigmoid())
        
        self.dense_init = nn.Conv1d(64, 128, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(128, 64)
        self.block2 = Dense1DBlock(192, 64)
        self.block3 = Dense1DBlock(256, 64)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(320, 128)

        # This model uses standard CrossEntropy which treats counts as independent categories
        self.regressor = nn.Linear(128, 1)
        self.classifier = nn.Linear(128, 5)

    def forward(self, x):
        x = self.stem2d(x)
        # Apply vertical attention weights across the spatial map
        attn = self.v_attn(x).squeeze(-1)
        x = torch.mean(x, dim=-1) * attn
        
        # Transition to 1D sequential processing
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.regressor(x), self.classifier(x)

class FinalBossNet(nn.Module):
    def __init__(self):
        super(FinalBossNet, self).__init__()
        # Refined 2D stem with asymmetric kernels to better target vertical signal paths
        self.stem2d = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=(7, 1), padding=(3, 0), bias=False),
            nn.BatchNorm2d(64), nn.GELU(),
            nn.Conv2d(64, 128, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.BatchNorm2d(128), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        
        self.v_attn = nn.Sequential(nn.Linear(27, 64), nn.ReLU(), nn.Linear(64, 1), nn.Sigmoid())
        self.dense_init = nn.Conv1d(128, 128, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(128, 128)
        self.block2 = Dense1DBlock(256, 128)
        self.block3 = Dense1DBlock(384, 128)
        self.block4 = Dense1DBlock(512, 128)
        
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(640, 256)
        self.regressor = nn.Linear(256, 1)
        self.classifier = nn.Linear(256, 5)

    def forward(self, x):
        x = self.stem2d(x)
        attn = self.v_attn(x).squeeze(-1)
        x = torch.mean(x, dim=-1) * attn
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.block4(x)
        x = self.avgpool(x).squeeze(-1)
        x = F.gelu(self.shared(x))
        return self.regressor(x), self.classifier(x)


class RadioDataset(Dataset):
    def __init__(self, df, img_dir, augment=False):
        self.df = df
        self.img_dir = img_dir
        self.augment = augment

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = int(self.df.iloc[idx, 1])
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
            
        if self.augment:
            # Vertical shift augmentation
            shift = np.random.randint(-15, 15)
            image = np.roll(image, shift, axis=0)
            if np.random.rand() > 0.5:
                image = cv2.GaussianBlur(image, (3, 3), 0)
                
        image = image.astype(np.float32) / 255.0
        # Return both regression and classification targets
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor([float(label)], dtype=torch.float32), torch.tensor(label - 1, dtype=torch.long)


def mixup_data(x, y1, y2, alpha=0.2):
    # Promoting model linearity via convex combination of training samples
    lam = np.random.beta(alpha, alpha) if alpha > 0 else 1
    batch_size = x.size()[0]
    index = torch.randperm(batch_size).to(x.device)
    mixed_x = lam * x + (1 - lam) * x[index, :]
    return mixed_x, y1, y1[index], y2, y2[index], lam


def validate_tta(model, val_loader, device):
    model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for images, reg_targets, cls_targets in val_loader:
            images, reg_targets = images.to(device), reg_targets.to(device)
            # Test-Time Augmentation via horizontal rolling to improve inference robustness
            outputs = []
            for shift in [0, -10, 10, -5, 5]:
                img_s = torch.roll(images, shift, dims=2)
                _, cls_out = model(img_s)
                outputs.append(F.softmax(cls_out, dim=1))
            avg_out = torch.stack(outputs).mean(0)
            preds = torch.argmax(avg_out, dim=1) + 1
            correct += (preds == reg_targets.flatten()).sum().item()
            total += images.size(0)
    return correct / total


def train_fold(fold, train_df, val_df, img_dir, device, epochs=100):
    print(f"\n--- Fold {fold} ---")
    train_loader = DataLoader(RadioDataset(train_df, img_dir, augment=True), batch_size=128, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDataset(val_df, img_dir, augment=False), batch_size=128, shuffle=False, num_workers=4)

    model = DenseHybridNet().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=0.0008, weight_decay=0.03)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    # Stochastic Weight Averaging components to identify broader minima
    swa_model = torch.optim.swa_utils.AveragedModel(model)
    swa_scheduler = torch.optim.swa_utils.SWALR(optimizer, swa_lr=0.0001)
    swa_start = int(epochs * 0.75)

    mse_crit = nn.HuberLoss()
    ce_crit = nn.CrossEntropyLoss(label_smoothing=0.1)

    # Utilizing automatic mixed precision for optimized GPU throughput if available
    scaler = torch.amp.GradScaler('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda')

    best_acc = 0
    for epoch in range(epochs):
        model.train()
        for img, reg, cls in train_loader:
            img, reg, cls = img.to(device), reg.to(device), cls.to(device)
            m_img, reg_a, reg_b, cls_a, cls_b, lam = mixup_data(img, reg, cls)

            optimizer.zero_grad()
            with torch.amp.autocast('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda'):
                r_out, c_out = model(m_img)
                # Combined Huber regression and Categorical CrossEntropy objective
                loss = lam * (0.5 * mse_crit(r_out, reg_a) + ce_crit(c_out, cls_a)) + \
                       (1 - lam) * (0.5 * mse_crit(r_out, reg_b) + ce_crit(c_out, cls_b))
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()

        if epoch >= swa_start:
            swa_model.update_parameters(model)
            swa_scheduler.step()
        else:
            scheduler.step()

        if (epoch + 1) % 20 == 0 or epoch == 0:
            acc = validate_tta(model, val_loader, device)
            if acc > best_acc:
                best_acc = acc
                torch.save(model.state_dict(), f"fold_{fold}_best.pth")
            print(f"Epoch {epoch + 1} | TTA Acc: {acc:.4f} (Best: {best_acc:.4f})")

    # Calibrate BatchNormalization running statistics for the averaged model
    torch.optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    swa_acc = validate_tta(swa_model, val_loader, device)
    print(f"Fold {fold} SWA Acc: {swa_acc:.4f}")
    
    # Save optimized weight states
    torch.save(swa_model.state_dict(), f"fold_{fold}_swa.pth")
    return max(best_acc, swa_acc)


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == 'cuda':
        print(f"Training initialized on GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("CUDA not available")

    base_dir = os.path.dirname(__file__)
    data_csv = os.path.abspath(os.path.join(base_dir, '..', 'data', 'train.csv'))
    train_dir = os.path.abspath(os.path.join(base_dir, '..', 'data', 'train'))
    
    df = pd.read_csv(data_csv)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)

    fold_results = []
    for fold, (train_idx, val_idx) in enumerate(kf.split(df)):
        train_df, val_df = df.iloc[train_idx], df.iloc[val_idx]
        res = train_fold(fold, train_df, val_df, train_dir, device, epochs=120)
        fold_results.append(res)

    print(f"\nULTIMATE MEAN ACC: {np.mean(fold_results):.4f}")


if __name__ == "__main__":
    main()
