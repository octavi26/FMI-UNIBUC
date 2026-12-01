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
from model import UltraRadioNet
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
        label = float(self.df.iloc[idx, 1])
        
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
        
        if self.augment:
            # Random Brightness/Contrast
            if np.random.rand() > 0.5:
                image = cv2.convertScaleAbs(image, alpha=1.2, beta=10)
            # SpecAugment-like Time Masking
            if np.random.rand() > 0.5:
                t = np.random.randint(0, 15)
                t0 = np.random.randint(0, 128 - t)
                image[t0:t0+t, :] = 0
            # Freq Masking
            if np.random.rand() > 0.5:
                f = np.random.randint(0, 8)
                f0 = np.random.randint(0, 55 - f)
                image[:, f0:f0+f] = 0

        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        
        # Soft Targets for Regression (similar to Label Smoothing)
        if self.augment:
            label = label + np.random.uniform(-0.15, 0.15)

        return torch.from_numpy(image), torch.tensor([label], dtype=torch.float32)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_ultra(data_csv, train_dir, epochs=100, batch_size=128, lr=0.0005):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"ULTRA TRAINING - Device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.15, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir, augment=True)
    val_dataset = RadioDataset(val_df, train_dir, augment=False)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = UltraRadioNet().to(device)
    criterion = nn.HuberLoss(delta=1.0)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.02)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    best_acc = 0
    start_time = time.time()
    
    print(f"Starting 100-epoch Ultra Push with Huber Loss and SE-ResNeXt backbone...")
    
    for epoch in range(epochs):
        model.train()
        for i, (images, labels) in enumerate(train_loader):
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                outputs = model(images)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
        scheduler.step()
        
        # Validation
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                    outputs = model(images)
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_model_ultra.pth")
            
        elapsed = time.time() - start_time
        progress = (epoch + 1) / epochs
        eta = (elapsed / progress) - elapsed
        
        print(f"Epoch {epoch+1}/100 | Val Acc: {acc:.4f} (Best: {best_acc:.4f}) | ETA: {format_time(eta)}")

    print(f"\nFinal Ultra Best Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_ultra('data/train.csv', 'data/train')
