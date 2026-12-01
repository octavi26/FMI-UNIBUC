import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
import sys
import time
from sklearn.model_selection import KFold

# --- ARCHITECTURES ---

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

class V10Net(nn.Module):
    def __init__(self, d_model=256):
        super(V10Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        self.branch1 = nn.Conv2d(1, 64, kernel_size=(3, 1), padding=(1, 0), bias=False)
        self.branch2 = nn.Conv2d(1, 64, kernel_size=(7, 1), padding=(3, 0), bias=False)
        self.branch3 = nn.Conv2d(1, 64, kernel_size=(11, 1), padding=(5, 0), bias=False)
        self.stem_bn = nn.InstanceNorm2d(192)
        self.stem_conv = nn.Conv2d(192, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False)
        self.pool = nn.MaxPool2d(kernel_size=(1, 2))
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1))
        self.rnn = nn.GRU(d_model, 256, num_layers=3, bidirectional=True, batch_first=True, dropout=0.3)
        self.dense_init = nn.Conv1d(512, 512, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(512, 512)
        self.block2 = ResNeXtBlock(512, 512)
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.dropout = nn.Dropout(0.4)
        self.shared = nn.Linear(512, 256)
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)
    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        x1 = self.branch1(x); x2 = self.branch2(x); x3 = self.branch3(x)
        x = torch.cat([x1, x2, x3], dim=1); x = F.gelu(self.stem_bn(x))
        x = self.pool(F.gelu(self.stem_conv(x)))
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1)
        x, _ = self.rnn(x); x = x.permute(0, 2, 1)
        x = self.dense_init(x); x = self.block1(x); x = self.block2(x)
        x = self.avgpool(x).squeeze(-1); x = self.dropout(F.gelu(self.shared(x)))
        return self.ordinal_head(x), self.regress_head(x)

class VerticalTower(nn.Module):
    def __init__(self, k_size, d_model):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(k_size, 1), padding=(k_size//2, 0), bias=False),
            nn.InstanceNorm2d(32), nn.GELU(),
            nn.Conv2d(32, 64, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.InstanceNorm2d(64), nn.GELU()
        )
        self.pool = nn.AdaptiveAvgPool2d((128, 1))
        self.rnn = nn.GRU(64, d_model//2, num_layers=1, bidirectional=True, batch_first=True)
    def forward(self, x):
        x = self.stem(x)
        x = self.pool(x).squeeze(-1).permute(0, 2, 1)
        x, _ = self.rnn(x)
        return x

class V11Net(nn.Module):
    def __init__(self, d_model=128):
        super(V11Net, self).__init__()
        self.gamma = nn.Parameter(torch.ones(1) * 0.5)
        self.tower1 = VerticalTower(3, d_model)
        self.tower2 = VerticalTower(7, d_model)
        self.tower3 = VerticalTower(15, d_model)
        self.dense_init = nn.Conv1d(d_model * 3, 256, kernel_size=3, padding=1)
        self.block1 = ResNeXtBlock(256, 256)
        self.block2 = ResNeXtBlock(256, 256)
        self.block3 = ResNeXtBlock(256, 256)
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.dropout = nn.Dropout(0.4)
        self.shared = nn.Linear(256, 256)
        self.ordinal_head = nn.Linear(256, 4) 
        self.regress_head = nn.Linear(256, 1)
    def forward(self, x):
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma))
        t1 = self.tower1(x); t2 = self.tower2(x); t3 = self.tower3(x)
        x = torch.cat([t1, t2, t3], dim=-1).permute(0, 2, 1)
        x = self.dense_init(x); x = self.block1(x); x = self.block2(x); x = self.block3(x)
        x = self.avgpool(x).squeeze(-1); x = self.dropout(F.gelu(self.shared(x)))
        return self.ordinal_head(x), self.regress_head(x)

# --- DATASETS ---

class RadioDataset(Dataset):
    def __init__(self, df, img_dir, is_test=False):
        self.df = df
        self.img_dir = img_dir
        self.is_test = is_test
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_id = row['id']
        label = int(row['label']) if not self.is_test else 0
        image = cv2.imread(os.path.join(self.img_dir, img_id), cv2.IMREAD_GRAYSCALE)
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), img_id, label

def format_time(seconds):
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

# --- ENSEMBLE ENGINE ---

def run_ultra_ensemble():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Ultra Ensemble Platform: {device}")
    
    weights_dir = 'ensemble_weights'
    
    # Load Models with Weights
    # models_per_fold[fold_id] = [(model, weight), ...]
    models_per_fold = {i: [] for i in range(5)}
    
    print("Loading V8 Models...")
    for f in range(5):
        m = V8Net().to(device)
        m.load_state_dict(torch.load(f"{weights_dir}/fold_{f}.pth", map_location=device))
        m.eval()
        models_per_fold[f].append((m, 1.2))
        
    print("Loading V10 Models...")
    for f in [0, 1, 4]:
        m = V10Net().to(device)
        m.load_state_dict(torch.load(f"{weights_dir}/best_v10_fold_{f}.pth", map_location=device))
        m.eval()
        models_per_fold[f].append((m, 1.2))

    print("Loading V11 Models...")
    for f in range(5):
        m = V11Net().to(device)
        m.load_state_dict(torch.load(f"submissions/v11/v11_fold_{f}_swa.pth", map_location=device))
        m.eval()
        models_per_fold[f].append((m, 0.6)) # Lower weight for V11 as requested

    # --- VALIDATION ---
    print("\n--- Step 1: Validating Full Ensemble (V8 + V10 + V11) ---")
    df_train = pd.read_csv('data/train.csv')
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    fold_accuracies = []
    shifts = [0, -5, 5, -10, 10]
    
    for fold_id, (t_idx, v_idx) in enumerate(kf.split(df_train)):
        val_df = df_train.iloc[v_idx]
        val_loader = DataLoader(RadioDataset(val_df, 'data/train'), batch_size=32, shuffle=False)
        ensemble = models_per_fold[fold_id]
        
        correct, total = 0, 0
        total_weight = sum(w for _, w in ensemble)
        
        with torch.no_grad():
            for imgs, _, labels in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                batch_probs = torch.zeros((imgs.size(0), 4), device=device)
                
                for m, weight in ensemble:
                    for s in shifts:
                        img_s = torch.roll(imgs, s, dims=3)
                        ord_out, _ = m(img_s)
                        batch_probs += torch.sigmoid(ord_out) * (weight / total_weight)
                
                avg_probs = batch_probs / len(shifts)
                preds = (avg_probs > 0.5).sum(dim=1) + 1
                correct += (preds == labels).sum().item()
                total += labels.size(0)
        
        acc = correct / total
        fold_accuracies.append(acc)
        print(f"Fold {fold_id} Accuracy: {acc:.4f} (models: {len(ensemble)})")

    mean_cv = np.mean(fold_accuracies)
    print(f"\nPREDICTED KAGGLE SCORE (Mean Ensemble CV): {mean_cv:.4f}")
    
    # --- PREDICTION ---
    print("\n--- Step 2: Generating Final Submission ---")
    df_test = pd.read_csv('data/test.csv')
    test_loader = DataLoader(RadioDataset(df_test, 'data/test', is_test=True), batch_size=32, shuffle=False)
    
    all_models_with_weights = []
    for f in range(5): all_models_with_weights.extend(models_per_fold[f])
    total_ensemble_weight = sum(w for _, w in all_models_with_weights)
    
    all_shifts = [0, -10, 10, -5, 5, -2, 2, -15, 15, 20]
    all_ids, all_preds = [], []
    start_time = time.time()
    
    with torch.no_grad():
        for imgs, ids, _ in test_loader:
            imgs = imgs.to(device)
            batch_probs = torch.zeros((imgs.size(0), 4), device=device)
            
            for m, weight in all_models_with_weights:
                for s in all_shifts:
                    img_s = torch.roll(imgs, s, dims=3)
                    ord_out, _ = m(img_s)
                    batch_probs += torch.sigmoid(ord_out) * (weight / total_ensemble_weight)
            
            avg_probs = batch_probs / len(all_shifts)
            preds = (avg_probs > 0.5).sum(dim=1) + 1
            all_ids.extend(ids)
            all_preds.extend(preds.cpu().numpy())
            elapsed = time.time() - start_time
            sys.stdout.write(f"\rPredicting: {len(all_ids)}/{len(df_test)} | Elapsed: {format_time(elapsed)}")
            sys.stdout.flush()

    pd.DataFrame({'id': all_ids, 'label': all_preds}).to_csv('submission_ultra.csv', index=False)
    print(f"\n\nSUCCESS! Predicted score: {mean_cv:.4f}. Submission: submission_ultra.csv")

if __name__ == "__main__":
    run_ultra_ensemble()
