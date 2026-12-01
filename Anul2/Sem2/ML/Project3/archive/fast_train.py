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

def train_fast():
    device = torch.device("cpu") # Forcing CPU since CUDA failed to install
    print(f"Starting training on {device}...")
    
    df = pd.read_csv('data/train.csv')
    # Use a subset for faster local execution if on CPU, but let's try 5000 samples
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, 'data/train')
    val_dataset = RadioDataset(val_df, 'data/train')
    
    # Increase batch size and workers for CPU
    train_loader = DataLoader(train_dataset, batch_size=256, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=256, shuffle=False, num_workers=0)
    
    model = RadioSignalCNN().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    epochs = 5 # Small number for quick report
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for i, (images, labels) in enumerate(train_loader):
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            if i % 10 == 0:
                print(f"Batch {i}/{len(train_loader)}, Loss: {loss.item():.4f}")
        
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                outputs = model(images)
                all_preds.extend(outputs.numpy().flatten())
                all_labels.extend(labels.numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        print(f"Epoch {epoch+1}/{epochs}, Train Loss: {total_loss/len(train_loader):.4f}, Val Acc: {acc:.4f}")

if __name__ == "__main__":
    train_fast()
