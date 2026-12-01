import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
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
            
        # Normalization and simple augmentation if needed
        image = image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0) # Add channel dim
        
        return torch.from_numpy(image), torch.tensor([label], dtype=torch.float32)

def train_model(data_csv, train_dir, epochs=50, batch_size=128, lr=0.0005):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # 80/20 Strategy
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, train_dir)
    val_dataset = RadioDataset(val_df, train_dir)
    
    # Optimize DataLoader
    num_workers = 4 if os.name == 'posix' else 0 # Windows can be buggy with multiproc data loading
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, pin_memory=True, num_workers=num_workers)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, pin_memory=True, num_workers=num_workers)
    
    model = RadioSignalCNN().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    
    # AMP Scaler
    scaler = GradScaler(enabled=(device.type == 'cuda'))
    
    best_acc = 0
    best_val_loss = float('inf')
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            with autocast(enabled=(device.type == 'cuda')):
                outputs = model(images)
                loss = criterion(outputs, labels)
            
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            
            train_loss += loss.item()
            
        model.eval()
        val_loss = 0
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                with autocast(enabled=(device.type == 'cuda')):
                    outputs = model(images)
                    loss = criterion(outputs, labels)
                val_loss += loss.item()
                
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        avg_train_loss = train_loss / len(train_loader)
        avg_val_loss = val_loss / len(val_loader)
        
        # Rounded Accuracy for ordinal classes
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        accuracy = np.mean(preds_rounded == all_labels)
        
        print(f"Epoch {epoch+1}/{epochs} - Train Loss: {avg_train_loss:.4f}, Val Loss: {avg_val_loss:.4f}, Rounded Acc: {accuracy:.4f}")
        
        scheduler.step()
        
        if accuracy > best_acc:
            best_acc = accuracy
            torch.save(model.state_dict(), "best_model.pth")
            
    print(f"\nFinal Best Validation Accuracy: {best_acc:.4f}")

if __name__ == "__main__":
    train_model('data/train.csv', 'data/train')
