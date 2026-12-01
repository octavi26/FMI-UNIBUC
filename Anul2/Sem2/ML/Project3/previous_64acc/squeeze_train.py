import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
import time
from model import RadioSignalCNN
from sklearn.model_selection import train_test_split

class RadioDataset(Dataset):
    def __init__(self, df, img_dir, jitter=False):
        self.df = df
        self.img_dir = img_dir
        self.jitter = jitter

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = float(self.df.iloc[idx, 1])
        
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
        
        # Simple augmentation for signals
        if self.jitter:
            # Horizontal flip (time/freq invariant flip)
            if np.random.rand() > 0.5:
                image = cv2.flip(image, 1)
            # Small Gaussian noise
            if np.random.rand() > 0.5:
                image = image + np.random.normal(0, 5, image.shape).astype(np.uint8)
                image = np.clip(image, 0, 255)
            # Label jitter (soft regression targets)
            label = label + np.random.uniform(-0.1, 0.1)

        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        return torch.from_numpy(image), torch.tensor([label], dtype=torch.float32)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_squeeze(data_csv, train_dir, epochs=80, batch_size=64, lr=0.0003):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.15, random_state=42) # Smaller val set for more training data
    
    train_dataset = RadioDataset(train_df, train_dir, jitter=True)
    val_dataset = RadioDataset(val_df, train_dir, jitter=False)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = RadioSignalCNN().to(device)
    criterion = nn.HuberLoss(delta=1.0)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=2e-2)
    scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=20, T_mult=2)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    total_steps = epochs * len(train_loader)
    current_step = 0
    start_time = time.time()
    best_acc = 0
    
    print(f"Starting Accuracy Squeeze: {epochs} epochs.")
    
    for epoch in range(epochs):
        model.train()
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                outputs = model(images)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
            current_step += 1
        
        scheduler.step()
        
        # Validation
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_model_squeeze.pth")
            
        elapsed = time.time() - start_time
        progress = (epoch + 1) / epochs
        eta = (elapsed / progress) - elapsed
        print(f"Epoch {epoch+1}/{epochs} | Acc: {acc:.4f} (Best: {best_acc:.4f}) | ETA: {format_time(eta)}")
            
    print(f"\nFinal Squeeze Best Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_squeeze('data/train.csv', 'data/train')
