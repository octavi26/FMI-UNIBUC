import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import time
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import KFold
from tqdm import tqdm

# --- SEEDING ---
def seed_everything(seed=42):
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

# --- ARCHITECTURE (V8) ---
class ResNeXtBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128, cardinality=32):
        super(ResNeXtBlock, self).__init__()
        self.bn1 = nn.InstanceNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)
        self.bn2 = nn.InstanceNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False)
    def forward(self, x):
        identity = x
        out = self.conv1(F.gelu(self.bn1(x)))
        out = self.conv2(F.gelu(self.bn2(out)))
        if identity.shape[1] != out.shape[1]: return out
        return out + identity

class V8Net(nn.Module):
    def __init__(self, d_model=128):
        super(V8Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        self.branch1 = nn.Conv2d(1, 32, kernel_size=(3, 1), padding=(1, 0), bias=False)
        self.branch2 = nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0), bias=False)
        self.branch3 = nn.Conv2d(1, 32, kernel_size=(11, 1), padding=(5, 0), bias=False)
        self.branch4 = nn.Conv2d(1, 32, kernel_size=(15, 1), padding=(7, 0), bias=False)
        self.stem_bn = nn.InstanceNorm2d(128)
        self.stem_conv = nn.Conv2d(128, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False)
        self.pool = nn.MaxPool2d(kernel_size=(1, 2))
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        self.rnn = nn.GRU(d_model, 128, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2)
        self.dense_init = nn.Conv1d(256, 256, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(256, 256)
        self.block2 = ResNeXtBlock(256, 256)
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.shared = nn.Linear(256, 256)
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)
    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x1 = self.branch1(x); x2 = self.branch2(x); x3 = self.branch3(x); x4 = self.branch4(x)
        x = torch.cat([x1, x2, x3, x4], dim=1); x = F.gelu(self.stem_bn(x))
        x = self.pool(F.gelu(self.stem_conv(x)))
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1)
        x, _ = self.rnn(x); x = x.permute(0, 2, 1)
        x = self.dense_init(x); x = self.block1(x); x = self.block2(x)
        x = self.avgpool(x).squeeze(-1); x = F.gelu(self.shared(x))
        return self.ordinal_head(x), self.regress_head(x)

# --- DATASET ---
class RadioDataset(Dataset):
    def __init__(self, df, img_dir, is_train=True):
        self.df = df
        self.img_dir = img_dir
        self.is_train = is_train
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_id, label = row['id'], int(row['label'])
        is_pseudo = row.get('is_pseudo', 0)
        
        # Check both train and test directories
        img_path = os.path.join("data/train", img_id)
        if not os.path.exists(img_path):
            img_path = os.path.join("data/test", img_id)
            
        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        if self.is_train:
            # V8 EXACT AUGMENTATION
            image = np.roll(image, np.random.randint(-20, 20), axis=1)
            if np.random.rand() > 0.7:
                h, w = image.shape
                scale = np.random.uniform(0.9, 1.1)
                image = cv2.resize(image, (w, int(h * scale)))
                if scale > 1: image = image[:h, :]
                else: image = np.pad(image, ((0, h - image.shape[0]), (0, 0)), mode='constant')
        image = image.astype(np.float32) / 255.0
        ordinal_label = np.zeros(4, dtype=np.float32)
        for i in range(4):
            if label > (i + 1): ordinal_label[i] = 1
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)]), torch.tensor([float(is_pseudo)])

# --- MIXUP (V8 EXACT) ---
def mixup_data(x, y_ord, y_reg, alpha=0.4):
    lam = np.random.beta(alpha, alpha) if alpha > 0 else 1
    batch_size = x.size()[0]
    index = torch.randperm(batch_size).to(x.device)
    mixed_x = lam * x + (1 - lam) * x[index, :]
    return mixed_x, y_ord, y_ord[index], y_reg, y_reg[index], lam

# --- TRAINING LOOP ---
def train_visualize():
    seed_everything(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training on: {device}")
    
    viz_dir = "Visualisations"
    os.makedirs(viz_dir, exist_ok=True)
    
    df_base = pd.read_csv("data/train.csv")
    df_base['is_pseudo'] = 0
    try:
        pseudo_df = pd.read_csv("submission.csv") 
        pseudo_df['is_pseudo'] = 1
        print(f"Loaded {len(pseudo_df)} pseudo-labels from root submission.csv")
    except Exception as e:
        print(f"Pseudo-labels not found (submission.csv): {e}. Training on raw data only.")
        pseudo_df = pd.DataFrame()

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    fold_histories = []
    
    all_folds_acc = {} 
    all_folds_gamma = {} 
    all_folds_lr = {}    
    
    for fold_id, (train_idx, val_idx) in enumerate(kf.split(df_base)):
        print(f"\n--- FOLD {fold_id} ---")
        train_df = pd.concat([df_base.iloc[train_idx], pseudo_df], ignore_index=True)
        val_df = df_base.iloc[val_idx]
        
        # Batch Size 64 (V8 Exact), pin_memory for faster GPU transfer
        train_loader = DataLoader(RadioDataset(train_df, "data/train", True), batch_size=64, shuffle=True, num_workers=8, pin_memory=True)
        val_loader = DataLoader(RadioDataset(val_df, "data/train", False), batch_size=64, shuffle=False, num_workers=8, pin_memory=True)
        
        model = V8Net().to(device)
        optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
        
        epochs = 130 # V8 Exact
        # OneCycleLR (V8 Exact)
        scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=2e-3, epochs=epochs, steps_per_epoch=len(train_loader))
        
        swa_model = optim.swa_utils.AveragedModel(model)
        swa_start = 100 # V8 Exact
        
        history = {'acc': [], 'loss': [], 'gamma': [], 'lr': [], 'swa_acc': None}
        best_acc = 0
        
        scaler = torch.amp.GradScaler('cuda')

        for epoch in range(epochs):
            model.train()
            running_loss = 0.0
            
            for imgs, ord_targets, reg_targets, is_pseudo in tqdm(train_loader, desc=f"Ep {epoch+1}/{epochs}", leave=False, mininterval=10):
                imgs, ord_targets, reg_targets = imgs.to(device), ord_targets.to(device), reg_targets.to(device)
                
                # MIXUP (V8 Exact)
                imgs, ord_a, ord_b, reg_a, reg_b, lam = mixup_data(imgs, ord_targets, reg_targets, 0.4)
                
                optimizer.zero_grad()
                with torch.amp.autocast('cuda'):
                    ord_out, reg_out = model(imgs)
                    
                    # Weight 0.8 (V8 Exact)
                    weight = torch.where(is_pseudo.to(device) > 0.5, 0.8, 1.0)
                    
                    loss_ord = lam * F.binary_cross_entropy_with_logits(ord_out, ord_a, reduction='none').mean(1) + \
                               (1 - lam) * F.binary_cross_entropy_with_logits(ord_out, ord_b, reduction='none').mean(1)
                    loss_reg = lam * F.huber_loss(reg_out, reg_a, reduction='none').flatten() + \
                               (1 - lam) * F.huber_loss(reg_out, reg_b, reduction='none').flatten()
                    
                    loss = ((loss_ord + 0.5 * loss_reg) * weight.flatten()).mean()
                
                scaler.scale(loss).backward()
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                scaler.step(optimizer)
                scaler.update()
                scheduler.step()
                
                running_loss += loss.item()
            
            if epoch >= swa_start:
                swa_model.update_parameters(model)
            
            current_lr = optimizer.param_groups[0]['lr']
            current_gamma = torch.sigmoid(model.gamma).item()
            
            model.eval()
            correct, total = 0, 0
            with torch.no_grad():
                for imgs, _, labels, _ in val_loader:
                    imgs, labels = imgs.to(device), labels.to(device)
                    ord_out, _ = model(imgs)
                    preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                    correct += (preds == labels.squeeze(-1)).sum().item()
                    total += labels.size(0)
            
            acc = correct / total
            history['acc'].append(acc)
            history['loss'].append(running_loss / len(train_loader))
            history['gamma'].append(current_gamma)
            history['lr'].append(current_lr)
            
            if acc > best_acc and epoch < swa_start: best_acc = acc
            if (epoch + 1) % 10 == 0:
                print(f"Epoch {epoch+1} | Acc: {acc:.4f} | Gamma: {current_gamma:.4f}")
        
        # Final SWA Evaluation
        optim.swa_utils.update_bn(train_loader, swa_model, device=device)
        swa_model.eval()
        correct, total = 0, 0
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for imgs, _, labels, _ in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                ord_out, _ = swa_model(imgs)
                preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                all_preds.extend(preds.cpu().numpy())
                all_labels.extend(labels.squeeze(-1).cpu().numpy())
                correct += (preds == labels.squeeze(-1)).sum().item()
                total += labels.size(0)
        
        swa_acc = correct / total
        history['swa_acc'] = swa_acc
        print(f"Fold {fold_id} Final SWA Acc: {swa_acc:.4f}")
        
        all_folds_acc[fold_id] = history['acc']
        all_folds_gamma[fold_id] = history['gamma']
        all_folds_lr[fold_id] = history['lr']
        
        # --- CONFUSION MATRIX ---
        cm = confusion_matrix(all_labels, all_preds)
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=range(1, 6), yticklabels=range(1, 6))
        plt.title(f"Confusion Matrix - Fold {fold_id} (SWA)")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")
        plt.savefig(f"{viz_dir}/cm_fold_{fold_id}.png")
        plt.close()
        
        fold_histories.append(history)

    # --- FINAL OVERLAY GRAPHS ---
    plt.figure(figsize=(12, 8))
    for f_id, accs in all_folds_acc.items():
        plt.plot(range(1, epochs+1), accs, label=f"Fold {f_id}")
    plt.axvline(x=100, color='r', linestyle='--', label='SWA Start')
    plt.title("Accuracy Evolution per Fold")
    plt.xlabel("Epoch")
    plt.ylabel("Validation Accuracy")
    plt.legend(); plt.grid(True)
    plt.savefig(f"{viz_dir}/accuracy_overlay.png"); plt.close()

    # --- GAMMA EVOLUTION GRAPH ---
    plt.figure(figsize=(12, 8))
    for f_id, gammas in all_folds_gamma.items():
        plt.plot(range(1, epochs+1), gammas, label=f"Fold {f_id}")
    plt.title("Learnable Gamma (Contrast) Evolution")
    plt.xlabel("Epoch")
    plt.ylabel("Sigmoid(Gamma) Value")
    plt.legend(); plt.grid(True)
    plt.savefig(f"{viz_dir}/gamma_evolution.png"); plt.close()

    # --- LEARNING RATE GRAPH ---
    plt.figure(figsize=(12, 8))
    plt.plot(range(1, epochs+1), all_folds_lr[0], color='green', label='LR (Cosine Annealing)')
    plt.title("Learning Rate Schedule")
    plt.xlabel("Epoch")
    plt.ylabel("LR")
    plt.legend(); plt.grid(True)
    plt.savefig(f"{viz_dir}/lr_schedule.png"); plt.close()

    # --- SWA PERFORMANCE SUMMARY ---
    plt.figure(figsize=(10, 6))
    fold_nums = [f"Fold {i}" for i in range(5)]
    best_vanilla = [max(h['acc']) for h in fold_histories]
    swa_accs = [h['swa_acc'] for h in fold_histories]
    
    x = np.arange(len(fold_nums))
    width = 0.35
    plt.bar(x - width/2, best_vanilla, width, label='Best Epoch Acc', color='skyblue')
    plt.bar(x + width/2, swa_accs, width, label='Final SWA Acc', color='salmon')
    plt.title("Comparison: Best Epoch vs SWA Performance")
    plt.xticks(x, fold_nums)
    plt.ylabel("Accuracy")
    plt.legend(); plt.ylim(0.5, 1.0)
    plt.savefig(f"{viz_dir}/swa_vs_vanilla.png"); plt.close()

    print("Graphs generated in /Visualisations directory.")

if __name__ == "__main__":
    train_visualize()
