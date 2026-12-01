import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
import time
from model import DenseHybridNet
from sklearn.model_selection import KFold

class RadioDataset(Dataset):
    def __init__(self, df, img_dir, augment=False):
        self.df = df
        self.img_dir = img_dir
        self.augment = augment
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = int(self.df.iloc[idx, 1])
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        if self.augment:
            shift = np.random.randint(-15, 15)
            image = np.roll(image, shift, axis=0)
            if np.random.rand() > 0.5: image = cv2.GaussianBlur(image, (3, 3), 0)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor([float(label)], dtype=torch.float32), torch.tensor(label-1, dtype=torch.long)

def mixup_data(x, y1, y2, alpha=0.2):
    lam = np.random.beta(alpha, alpha) if alpha > 0 else 1
    index = torch.randperm(x.size()[0]).cuda()
    mixed_x = lam * x + (1 - lam) * x[index, :]
    return mixed_x, y1, y1[index], y2, y2[index], lam

def validate_tta(model, val_loader, device):
    model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for images, reg_targets, cls_targets in val_loader:
            images, reg_targets = images.to(device), reg_targets.to(device)
            # 5-fold TTA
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
    train_loader = DataLoader(RadioDataset(train_df, img_dir, augment=True), batch_size=128, shuffle=True)
    val_loader = DataLoader(RadioDataset(val_df, img_dir, augment=False), batch_size=128, shuffle=False)
    
    model = DenseHybridNet().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=0.0008, weight_decay=0.03)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    # SWA Components
    swa_model = torch.optim.swa_utils.AveragedModel(model)
    swa_scheduler = torch.optim.swa_utils.SWALR(optimizer, swa_lr=0.0001)
    swa_start = int(epochs * 0.75)
    
    mse_crit = nn.HuberLoss()
    ce_crit = nn.CrossEntropyLoss(label_smoothing=0.1)
    scaler = torch.amp.GradScaler('cuda')
    
    best_acc = 0
    for epoch in range(epochs):
        model.train()
        for img, reg, cls in train_loader:
            img, reg, cls = img.to(device), reg.to(device), cls.to(device)
            m_img, reg_a, reg_b, cls_a, cls_b, lam = mixup_data(img, reg, cls)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                r_out, c_out = model(m_img)
                loss = lam * (0.5*mse_crit(r_out, reg_a) + ce_crit(c_out, cls_a)) + \
                       (1-lam) * (0.5*mse_crit(r_out, reg_b) + ce_crit(c_out, cls_b))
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
            print(f"Epoch {epoch+1} | TTA Acc: {acc:.4f} (Best: {best_acc:.4f})")
            
    # Final SWA update
    torch.optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    swa_acc = validate_tta(swa_model, val_loader, device)
    print(f"Fold {fold} SWA Acc: {swa_acc:.4f}")
    torch.save(swa_model.state_dict(), f"fold_{fold}_swa.pth")
    return max(best_acc, swa_acc)

def run_ultimate_cv(data_csv, train_dir):
    device = torch.device("cuda")
    df = pd.read_csv(data_csv)
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    fold_results = []
    for fold, (train_idx, val_idx) in enumerate(kf.split(df)):
        train_df, val_df = df.iloc[train_idx], df.iloc[val_idx]
        res = train_fold(fold, train_df, val_df, train_dir, device, epochs=120)
        fold_results.append(res)
        
    print(f"\nULTIMATE CV MEAN ACC: {np.mean(fold_results):.4f}")

if __name__ == "__main__":
    run_ultimate_cv('data/train.csv', 'data/train')
