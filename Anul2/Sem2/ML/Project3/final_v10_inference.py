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

# --- ARCHITECTURE (V10) ---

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

# --- INFERENCE ENGINE ---

def run_final_v10_inference():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Final V10 Inference Engine on {device}\n")
    
    weights_dir = 'ensemble_weights'
    
    # We only have V10 weights for folds 0, 1, and 4
    v10_folds = [0, 1, 4]
    models = []
    
    print("--- LOADING V10 MODELS ---")
    for f in v10_folds:
        path = f"{weights_dir}/v10_true_fold_{f}.pth"
        if os.path.exists(path):
            m = V10Net().to(device)
            m.load_state_dict(torch.load(path, map_location=device))
            m.eval()
            models.append(m)
            print(f"Loaded V10 Fold {f}")
        else:
            print(f"CRITICAL ERROR: Could not find V10 Fold {f} weights at {path}")
            return
            
    shifts = [0, -10, 10, -5, 5, -2, 2, -15, 15, 20] # Full 10-fold TTA

    # 1. VERIFY LOCAL CV (ONLY FOR THE FOLDS WE HAVE)
    print("\n--- STEP 1: VERIFYING V10 LOCAL CV ---")
    df_train = pd.read_csv('data/train.csv')
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    fold_accuracies = []
    
    for fold_id, (t_idx, v_idx) in enumerate(kf.split(df_train)):
        if fold_id not in v10_folds:
            continue # Skip validation for folds where we don't have the V10 model
            
        val_df = df_train.iloc[v_idx]
        val_loader = DataLoader(RadioDataset(val_df, 'data/train'), batch_size=32, shuffle=False)
        
        # In standard CV, the model for fold_id is evaluated on the validation set for fold_id
        # We find the corresponding model in our list
        model_idx = v10_folds.index(fold_id)
        m = models[model_idx]
        
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, _, labels in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                batch_probs = torch.zeros((imgs.size(0), 4), device=device)
                
                for s in shifts:
                    img_s = torch.roll(imgs, s, dims=3)
                    ord_out, _ = m(img_s)
                    batch_probs += torch.sigmoid(ord_out)
                
                avg_probs = batch_probs / len(shifts)
                preds = (avg_probs > 0.5).sum(dim=1) + 1
                correct += (preds == labels).sum().item()
                total += labels.size(0)
        
        acc = correct / total
        fold_accuracies.append(acc)
        print(f"V10 Fold {fold_id} Verified Acc: {acc:.4f}")

    final_verified_cv = np.mean(fold_accuracies)
    print(f"==================================================")
    print(f"UNDENIABLE PURE V10 LOCAL CV SCORE: {final_verified_cv:.4f} (Averaged over folds 0, 1, 4)")
    print(f"==================================================\n")

    # 2. GENERATE SUBMISSION
    print("--- STEP 2: GENERATING FINAL V10 SUBMISSION ---")
    df_test = pd.read_csv('data/test.csv')
    test_loader = DataLoader(RadioDataset(df_test, 'data/test', is_test=True), batch_size=32, shuffle=False)
    
    all_ids, all_preds = [], []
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
            preds = (avg_probs > 0.5).sum(dim=1) + 1
            all_ids.extend(ids)
            all_preds.extend(preds.cpu().numpy())
            
            elapsed = time.time() - start_time
            sys.stdout.write(f"\rPredicting: {len(all_ids)}/{len(df_test)} | Elapsed: {format_time(elapsed)}")
            sys.stdout.flush()

    pd.DataFrame({'id': all_ids, 'label': all_preds}).to_csv('final_v10_submission.csv', index=False)
    print(f"\n\nSUCCESS! Final Submission generated using exclusively V10 weights.")

if __name__ == "__main__":
    run_final_v10_inference()
