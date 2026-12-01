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
from model import AdvancedRadioNet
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
        label = int(self.df.iloc[idx, 1]) # Integer 1-5
        
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
        
        if self.augment:
            # Time Masking
            if np.random.rand() > 0.5:
                t = np.random.randint(0, 10)
                t0 = np.random.randint(0, 128 - t)
                image[t0:t0+t, :] = 0
            # Freq Masking
            if np.random.rand() > 0.5:
                f = np.random.randint(0, 5)
                f0 = np.random.randint(0, 55 - f)
                image[:, f0:f0+f] = 0
            # Noise
            if np.random.rand() > 0.5:
                image = image + np.random.normal(0, 3, image.shape).astype(np.uint8)

        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        
        # CORAL label preparation (rank targets)
        # label 1 -> [0, 0, 0, 0]
        # label 2 -> [1, 0, 0, 0]
        # label 3 -> [1, 1, 0, 0]
        # label 4 -> [1, 1, 1, 0]
        # label 5 -> [1, 1, 1, 1]
        levels = [1 if label > i else 0 for i in range(1, 5)]
        
        return torch.from_numpy(image), torch.tensor(levels, dtype=torch.float32)

def coral_loss(logits, levels):
    # Logits: [Batch, 4], Levels: [Batch, 4]
    val = -torch.sum((F.logsigmoid(logits) * levels + (F.logsigmoid(-logits) * (1 - levels))), dim=1)
    return torch.mean(val)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_overnight(data_csv, train_dir, epochs=100, batch_size=128, lr=0.001):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"OVERNIGHT PUSH - Device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir, augment=True)
    val_dataset = RadioDataset(val_df, train_dir, augment=False)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True, num_workers=0)
    
    model = AdvancedRadioNet().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.05)
    # Long Cosine Schedule for overnight run
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    best_acc = 0
    start_time = time.time()
    
    print(f"Starting 300-epoch Deep Push with CORAL Loss...")
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for images, levels in train_loader:
            images, levels = images.to(device), levels.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                logits = model(images)
                loss = coral_loss(logits, levels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            train_loss += loss.item()
            
        scheduler.step()
        
        # Validation
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, levels in val_loader:
                images, levels = images.to(device), levels.to(device)
                with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                    logits = model(images)
                    # Convert CORAL logits to predicted labels
                    # Predicted label = 1 + sum(sigmoid(logits) > 0.5)
                    probs = torch.sigmoid(logits)
                    preds = (probs > 0.5).sum(dim=1) + 1
                    actual = levels.sum(dim=1) + 1
                    correct += (preds == actual).sum().item()
                    total += images.size(0)
        
        acc = correct / total
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_advanced_coral.pth")
            
        elapsed = time.time() - start_time
        progress = (epoch + 1) / epochs
        eta = (elapsed / progress) - elapsed
        
        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"Epoch {epoch+1}/{epochs} | Val Acc: {acc:.4f} (Best: {best_acc:.4f}) | Elapsed: {format_time(elapsed)} | ETA: {format_time(eta)}")

    print(f"\nFinal Best Overnight Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_overnight('data/train.csv', 'data/train')
