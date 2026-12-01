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
from model import HorizonNet
from sklearn.model_selection import KFold
from tqdm import tqdm

class RadioDatasetV2(Dataset):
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
            w_shift = np.random.randint(-10, 10)
            image = np.roll(image, w_shift, axis=1)
            if np.random.rand() > 0.7:
                mask_h = np.random.randint(2, 8)
                mask_start = np.random.randint(0, 128 - mask_h)
                image[mask_start:mask_start+mask_h, :] = 0
        image = image.astype(np.float32) / 255.0
        ordinal_label = np.zeros(4, dtype=np.float32)
        for i in range(4):
            if label > (i + 1): ordinal_label[i] = 1
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor(label)

def train_fold(fold, train_df, val_df, img_dir, device, epochs=75):
    print(f"\n--- Training Fold {fold} ---")
    train_loader = DataLoader(RadioDatasetV2(train_df, img_dir, augment=True), batch_size=64, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDatasetV2(val_df, img_dir, augment=False), batch_size=64, shuffle=False, num_workers=4)
    model = HorizonNet().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=0.0005, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=15, T_mult=2)
    scaler = torch.amp.GradScaler('cuda')
    best_acc = 0
    pbar = tqdm(range(epochs), desc=f"Fold {fold} Progress")
    for epoch in pbar:
        model.train()
        for img, ord_target, _ in train_loader:
            img, ord_target = img.to(device), ord_target.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                output = model(img)
                loss = F.binary_cross_entropy_with_logits(output, ord_target)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        scheduler.step()
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for img, _, labels in val_loader:
                img, labels = img.to(device), labels.to(device)
                logits = model(img)
                preds = (torch.sigmoid(logits) > 0.5).sum(dim=1) + 1
                correct += (preds == labels).sum().item()
                total += labels.size(0)
        acc = correct / total
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), f"best_fold_{fold}.pth")
    return best_acc

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    df = pd.read_csv('data/train.csv')
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    fold_accs = []
    for fold, (t_idx, v_idx) in enumerate(kf.split(df)):
        t_df, v_df = df.iloc[t_idx], df.iloc[v_idx]
        acc = train_fold(fold, t_df, v_df, 'data/train', device)
        fold_accs.append(acc)
    print(f"\nMean CV Accuracy: {np.mean(fold_accs):.4f}")

if __name__ == "__main__":
    main()
