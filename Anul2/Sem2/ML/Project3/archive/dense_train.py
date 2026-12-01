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
from sklearn.model_selection import train_test_split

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
            # Shift signal vertically (time shift invariance)
            shift = np.random.randint(-15, 15)
            image = np.roll(image, shift, axis=0)
            if np.random.rand() > 0.5:
                image = cv2.GaussianBlur(image, (3, 3), 0)

        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        
        return torch.from_numpy(image), torch.tensor([float(label)], dtype=torch.float32), torch.tensor(label-1, dtype=torch.long)

def mixup_data(x, y1, y2, alpha=0.2):
    if alpha > 0:
        lam = np.random.beta(alpha, alpha)
    else:
        lam = 1
    batch_size = x.size()[0]
    index = torch.randperm(batch_size).cuda()
    mixed_x = lam * x + (1 - lam) * x[index, :]
    y1_a, y1_b = y1, y1[index]
    y2_a, y2_b = y2, y2[index]
    return mixed_x, y1_a, y1_b, y2_a, y2_b, lam

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_dense(data_csv, train_dir, epochs=200, batch_size=128, lr=0.0008):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"DENSE-HYBRID OVERNIGHT - Device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.15, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir, augment=True)
    val_dataset = RadioDataset(val_df, train_dir, augment=False)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = DenseHybridNet().to(device)
    mse_criterion = nn.HuberLoss()
    ce_criterion = nn.CrossEntropyLoss()
    
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=40, T_mult=2)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    best_acc = 0
    start_time = time.time()
    
    print(f"Starting 200-epoch Dense-Hybrid Push with Mixup...")
    
    for epoch in range(epochs):
        model.train()
        for images, reg_targets, cls_targets in train_loader:
            images, reg_targets, cls_targets = images.to(device), reg_targets.to(device), cls_targets.to(device)
            
            # Mixup
            mixed_images, reg_a, reg_b, cls_a, cls_b, lam = mixup_data(images, reg_targets, cls_targets)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                reg_out, cls_out = model(mixed_images)
                
                loss_reg = lam * mse_criterion(reg_out, reg_a) + (1 - lam) * mse_criterion(reg_out, reg_b)
                loss_cls = lam * ce_criterion(cls_out, cls_a) + (1 - lam) * ce_criterion(cls_out, cls_b)
                loss = 0.5 * loss_reg + 1.0 * loss_cls
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
        scheduler.step()
        
        # Validation
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, reg_targets, cls_targets in val_loader:
                images, reg_targets, cls_targets = images.to(device), reg_targets.to(device), cls_targets.to(device)
                with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                    reg_out, cls_out = model(images)
                
                # Hybrid Logic: Prediction is argmax of classification
                preds = torch.argmax(cls_out, dim=1) + 1
                actual = reg_targets.flatten()
                correct += (preds == actual).sum().item()
                total += images.size(0)
        
        acc = correct / total
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_model_dense.pth")
            
        elapsed = time.time() - start_time
        progress = (epoch + 1) / epochs
        eta = (elapsed / progress) - elapsed
        
        if (epoch + 1) % 10 == 0 or epoch == 0:
            print(f"Epoch {epoch+1}/200 | Val Acc: {acc:.4f} (Best: {best_acc:.4f}) | ETA: {format_time(eta)}")

    print(f"\nFinal Best Dense-Hybrid Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_dense('data/train.csv', 'data/train')
