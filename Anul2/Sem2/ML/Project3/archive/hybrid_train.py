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
from model import HybridRadioNet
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
            shift = np.random.randint(-10, 10)
            image = np.roll(image, shift, axis=0)
            # Add subtle vertical noise
            if np.random.rand() > 0.5:
                noise = np.random.normal(0, 5, (128, 1)).repeat(55, axis=1)
                image = np.clip(image + noise, 0, 255).astype(np.uint8)

        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        
        # Classification target (0-4) and Regression target (1-5)
        return torch.from_numpy(image), torch.tensor([float(label)], dtype=torch.float32), torch.tensor(label-1, dtype=torch.long)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_hybrid(data_csv, train_dir, epochs=100, batch_size=128, lr=0.001):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"HYBRID TRAINING - Device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.15, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir, augment=True)
    val_dataset = RadioDataset(val_df, train_dir, augment=False)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = HybridRadioNet().to(device)
    mse_criterion = nn.HuberLoss()
    ce_criterion = nn.CrossEntropyLoss()
    
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=lr*2, steps_per_epoch=len(train_loader), epochs=epochs)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    best_acc = 0
    start_time = time.time()
    
    print(f"Starting 100-epoch Hybrid Push...")
    
    for epoch in range(epochs):
        model.train()
        for images, reg_targets, cls_targets in train_loader:
            images, reg_targets, cls_targets = images.to(device), reg_targets.to(device), cls_targets.to(device)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                reg_out, cls_out = model(images)
                loss = mse_criterion(reg_out, reg_targets) + ce_criterion(cls_out, cls_targets)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            
        # Validation
        model.eval()
        correct = 0
        total = 0
        all_reg_preds = []
        with torch.no_grad():
            for images, reg_targets, cls_targets in val_loader:
                images, reg_targets, cls_targets = images.to(device), reg_targets.to(device), cls_targets.to(device)
                with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                    reg_out, cls_out = model(images)
                
                # Use ensemble logic for prediction
                reg_preds = torch.round(torch.clamp(reg_out, 1, 5)).flatten()
                cls_preds = torch.argmax(cls_out, dim=1) + 1
                
                # Hybrid prediction (averaging or voting)
                # Let's trust classification slightly more if they disagree, or just use reg
                final_preds = reg_preds # Using reg as base as requested previously
                
                actual = reg_targets.flatten()
                correct += (final_preds == actual).sum().item()
                total += images.size(0)
        
        acc = correct / total
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_model_hybrid.pth")
            
        elapsed = time.time() - start_time
        progress = (epoch + 1) / epochs
        eta = (elapsed / progress) - elapsed
        
        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"Epoch {epoch+1}/100 | Hybrid Acc: {acc:.4f} (Best: {best_acc:.4f}) | ETA: {format_time(eta)}")

    print(f"\nFinal Hybrid Best Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_hybrid('data/train.csv', 'data/train')
