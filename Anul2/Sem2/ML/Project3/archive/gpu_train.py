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
from torch.cuda.amp import GradScaler, autocast

class RadioDataset(Dataset):
    def __init__(self, df, img_dir):
        self.df = df
        self.img_dir = img_dir

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = float(self.df.iloc[idx, 1])
        if image is None:
            image = np.zeros((128, 55), dtype=np.uint8)
        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)
        return torch.from_numpy(image), torch.tensor([label], dtype=torch.float32)

def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def train_model(data_csv, train_dir, epochs=30, batch_size=64, lr=0.001):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
    
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir)
    val_dataset = RadioDataset(val_df, train_dir)
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True)
    
    model = RadioSignalCNN().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.AdamW(model.parameters(), lr=lr)
    scaler = GradScaler(enabled=(device.type == 'cuda'))
    
    total_steps = epochs * len(train_loader)
    current_step = 0
    start_time = time.time()
    
    print(f"Starting training: {epochs} epochs, {len(train_loader)} steps per epoch.")
    
    for epoch in range(epochs):
        model.train()
        epoch_start = time.time()
        for i, (images, labels) in enumerate(train_loader):
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            with autocast(enabled=(device.type == 'cuda')):
                outputs = model(images)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
            current_step += 1
            if current_step % 20 == 0 or current_step == total_steps:
                elapsed = time.time() - start_time
                progress = current_step / total_steps
                eta = (elapsed / progress) - elapsed
                
                print(f"Step [{current_step}/{total_steps}] | "
                      f"Prog: {progress*100:.1f}% | "
                      f"Loss: {loss.item():.4f} | "
                      f"Elapsed: {format_time(elapsed)} | "
                      f"ETA: {format_time(eta)}")
        
        # Validation
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                with autocast(enabled=(device.type == 'cuda')):
                    outputs = model(images)
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        print(f"--- Epoch {epoch+1} Summary: Val Acc: {acc:.4f} ---")

if __name__ == "__main__":
    train_model('data/train.csv', 'data/train')
