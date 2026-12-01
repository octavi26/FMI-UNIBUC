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
from scipy.stats import entropy

class RadioDataset(Dataset):
    def __init__(self, df, img_dir):
        self.df = df
        self.img_dir = img_dir

    def calculate_features(self, img):
        # 1. Shannon Entropy
        hist = cv2.calcHist([img], [0], None, [256], [0, 256])
        hist = hist.flatten() / (hist.sum() + 1e-7)
        ent = entropy(hist, base=2)
        
        # 2. Zero Crossing Rate (proxy for signal frequency/noise)
        zcr = np.mean(np.diff(np.sign(img.astype(float) - 127)) != 0)
        
        # 3. Intensity Standard Deviation (Vertical lines intensity)
        row_sums = np.sum(img, axis=1)
        row_std = np.std(row_sums) / (img.shape[0] * 255) # Normalized
        
        return np.array([ent, zcr, row_std], dtype=np.float32)

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = float(self.df.iloc[idx, 1])
        
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
            
        extra_feats = self.calculate_features(image)
        
        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        
        return torch.from_numpy(image), torch.from_numpy(extra_feats), torch.tensor([label], dtype=torch.float32)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_fine_tuned(data_csv, train_dir, epochs=40, batch_size=128, lr=0.0008):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir)
    val_dataset = RadioDataset(val_df, train_dir)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = RadioSignalCNN(num_extra_features=3).to(device)
    criterion = nn.MSELoss()
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-3)
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=lr*2, steps_per_epoch=len(train_loader), epochs=epochs)
    
    scaler = torch.amp.GradScaler('cuda', enabled=(device.type == 'cuda'))
    
    total_steps = epochs * len(train_loader)
    current_step = 0
    start_time = time.time()
    best_acc = 0
    
    print(f"Starting fine-tuned training: {epochs} epochs.")
    
    for epoch in range(epochs):
        model.train()
        for i, (images, feats, labels) in enumerate(train_loader):
            images, feats, labels = images.to(device), feats.to(device), labels.to(device)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                outputs = model(images, feats)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            
            current_step += 1
            if current_step % 50 == 0:
                elapsed = time.time() - start_time
                progress = current_step / total_steps
                eta = (elapsed / progress) - elapsed
                print(f"[{format_time(elapsed)} < {format_time(eta)}] {progress*100:.1f}% | Loss: {loss.item():.4f}")
        
        # Validation
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, feats, labels in val_loader:
                images, feats, labels = images.to(device), feats.to(device), labels.to(device)
                with torch.amp.autocast('cuda', enabled=(device.type == 'cuda')):
                    outputs = model(images, feats)
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        print(f"--- Epoch {epoch+1} Acc: {acc:.4f} ---")
        
        if acc > best_acc:
            best_acc = acc
            torch.save(model.state_dict(), "best_fine_tuned.pth")
            
    print(f"\nFinal Best Accuracy with Feature Engineering: {best_acc:.4f}")

if __name__ == "__main__":
    train_fine_tuned('data/train.csv', 'data/train')
