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
import scipy.optimize as opt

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

# --- OPTIMIZATION ENGINE ---
def run_optimization():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Rescue Engine (Threshold Optimization) on {device}\n")
    
    weights_dir = 'ensemble_weights'
    shifts = [0, -10, 10, -5, 5, -2, 2, -15, 15, 20]
    
    # Load Models
    models = []
    for f in range(5):
        m = V8Net().to(device)
        m.load_state_dict(torch.load(f"{weights_dir}/fold_{f}.pth", map_location=device))
        m.eval()
        models.append(m)

    df_train = pd.read_csv('data/train.csv')
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    print("--- STEP 1: GATHERING OOF PREDICTIONS ---")
    oof_probs = np.zeros((len(df_train), 4))
    oof_labels = np.zeros(len(df_train))
    
    start_time = time.time()
    for fold_id, (t_idx, v_idx) in enumerate(kf.split(df_train)):
        val_df = df_train.iloc[v_idx]
        val_loader = DataLoader(RadioDataset(val_df, 'data/train'), batch_size=64, shuffle=False)
        model = models[fold_id]
        
        fold_probs = []
        fold_targets = []
        with torch.no_grad():
            for imgs, _, labels in val_loader:
                imgs = imgs.to(device)
                batch_probs = torch.zeros((imgs.size(0), 4), device=device)
                
                for s in shifts:
                    img_s = torch.roll(imgs, s, dims=3)
                    ord_out, _ = model(img_s)
                    batch_probs += torch.sigmoid(ord_out)
                
                avg_probs = batch_probs / len(shifts)
                fold_probs.extend(avg_probs.cpu().numpy())
                fold_targets.extend(labels.numpy())
                
        oof_probs[v_idx] = np.array(fold_probs)
        oof_labels[v_idx] = np.array(fold_targets)
        
        # Calculate standard 0.5 accuracy for baseline
        standard_preds = (np.array(fold_probs) > 0.5).sum(axis=1) + 1
        acc = np.mean(standard_preds == np.array(fold_targets))
        print(f"Fold {fold_id} Base Acc: {acc:.4f}")

    base_cv = np.mean((oof_probs > 0.5).sum(axis=1) + 1 == oof_labels)
    print(f"\nBASE V8 OOF CV: {base_cv:.4f} (This is what you had before)")

    print("\n--- STEP 2: OPTIMIZING THRESHOLDS ---")
    def loss_func(thresholds):
        # Enforce ordering: t1 <= t2 <= t3 <= t4
        if not (thresholds[0] <= thresholds[1] <= thresholds[2] <= thresholds[3]):
            return 9999.0
        
        preds = np.zeros(len(oof_probs))
        # Condition 1: prob > th1
        cond1 = oof_probs[:, 0] > thresholds[0]
        cond2 = oof_probs[:, 1] > thresholds[1]
        cond3 = oof_probs[:, 2] > thresholds[2]
        cond4 = oof_probs[:, 3] > thresholds[3]
        
        preds = cond1.astype(int) + cond2.astype(int) + cond3.astype(int) + cond4.astype(int) + 1
        accuracy = np.mean(preds == oof_labels)
        return -accuracy # Minimize negative accuracy
        
    initial_thresholds = [0.4, 0.45, 0.5, 0.55]
    bounds = [(0.1, 0.9), (0.1, 0.9), (0.1, 0.9), (0.1, 0.9)]
    
    result = opt.minimize(loss_func, initial_thresholds, method='Powell', bounds=bounds)
    best_th = result.x
    best_cv = -result.fun
    
    print(f"OPTIMAL THRESHOLDS FOUND: {best_th}")
    print(f"==================================================")
    print(f"OPTIMIZED UNDENIABLE LOCAL CV SCORE: {best_cv:.4f}")
    print(f"==================================================\n")
    
    if best_cv < 0.775:
        print("WARNING: Even with threshold optimization, we fell short of 77.5%.")
        print("We must proceed with it, as we have no other non-training options.")

    # --- PREDICTION ---
    print("\n--- STEP 3: GENERATING OPTIMIZED SUBMISSION ---")
    df_test = pd.read_csv('data/test.csv')
    test_loader = DataLoader(RadioDataset(df_test, 'data/test', is_test=True), batch_size=64, shuffle=False)
    
    all_ids, all_probs = [], []
    start_time = time.time()
    
    with torch.no_grad():
        for imgs, ids, _ in test_loader:
            imgs = imgs.to(device)
            batch_probs = torch.zeros((imgs.size(0), 4), device=device)
            
            for m in models:
                for s in shifts:
                    img_s = torch.roll(imgs, s, dims=3)
                    ord_out, _ = m(img_s)
                    batch_probs += torch.sigmoid(ord_out)
            
            avg_probs = batch_probs / (len(models) * len(shifts))
            all_ids.extend(ids)
            all_probs.extend(avg_probs.cpu().numpy())
            
            elapsed = time.time() - start_time
            sys.stdout.write(f"\rPredicting: {len(all_ids)}/{len(df_test)} | Elapsed: {format_time(elapsed)}")
            sys.stdout.flush()

    all_probs = np.array(all_probs)
    c1 = all_probs[:, 0] > best_th[0]
    c2 = all_probs[:, 1] > best_th[1]
    c3 = all_probs[:, 2] > best_th[2]
    c4 = all_probs[:, 3] > best_th[3]
    final_preds = c1.astype(int) + c2.astype(int) + c3.astype(int) + c4.astype(int) + 1

    pd.DataFrame({'id': all_ids, 'label': final_preds}).to_csv('final_rescue_submission.csv', index=False)
    print(f"\n\nSUCCESS! Final Submission generated with optimized boundaries.")

if __name__ == "__main__":
    run_optimization()
