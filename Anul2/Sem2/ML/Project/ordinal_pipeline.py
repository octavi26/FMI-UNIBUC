import os
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import time
from torch.utils.data import Dataset, DataLoader
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.ndimage import gaussian_filter

class SignalAugmentor:
    def __init__(self, noise_pool):
        self.noise_pool = noise_pool

    def inject_signals(self, n):
        idx = np.random.randint(0, len(self.noise_pool))
        img = self.noise_pool[idx].copy()
        h, w = img.shape
        for _ in range(n):
            x_start = np.random.randint(5, w - 5)
            drift = np.random.uniform(-0.05, 0.05)
            amplitude = np.random.uniform(0.3, 1.0)
            for y in range(h):
                x = int(x_start + y * drift)
                if 0 <= x < w:
                    img[y, x] = max(img[y, x], amplitude)
        return img

class RFDataset(Dataset):
    def __init__(self, df, img_dir, augmentor=None, synth_ratio=0.3):
        self.df = df
        self.img_dir = img_dir
        self.augmentor = augmentor
        self.synth_ratio = synth_ratio

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        if self.augmentor and np.random.rand() < self.synth_ratio:
            n = np.random.randint(1, 5)
            img = self.augmentor.inject_signals(n)
            label = float(n)
        else:
            row = self.df.iloc[idx]
            img = imread(os.path.join(self.img_dir, row['id']))
            if len(img.shape) == 3:
                if img.shape[2] == 4: img = img[:, :, :3]
                img = rgb2gray(img)
            label = float(row['label'] - 1)

        img = np.log1p(img.astype(np.float32))
        bg = gaussian_filter(img, sigma=5)
        img = img - bg
        img = (img - np.mean(img)) / (np.std(img) + 1e-6)
        
        return torch.from_numpy(img).unsqueeze(0).float(), torch.tensor([label]).float()

class OrdinalAsymmetricCNN(nn.Module):
    def __init__(self):
        super(OrdinalAsymmetricCNN, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0)),
            nn.BatchNorm2d(32), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(4, 2)),
            nn.Conv2d(32, 64, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(64), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 1)),
            nn.Conv2d(64, 128, kernel_size=(3, 3), padding=(1, 1)),
            nn.BatchNorm2d(128), nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.embedding_layer = nn.Sequential(
            nn.Linear(128, 512),
            nn.ReLU(),
            nn.Dropout(0.3)
        )
        self.regressor = nn.Linear(512, 1)

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        emb = self.embedding_layer(x)
        count = self.regressor(emb)
        return count, emb

def train_ordinal_model(model, train_loader, val_loader, epochs=10, device='cuda'):
    model.to(device)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    criterion = nn.SmoothL1Loss()
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for imgs, targets in train_loader:
            imgs, targets = imgs.to(device), targets.to(device)
            optimizer.zero_grad()
            preds, _ = model(imgs)
            loss = criterion(preds, targets)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            
        model.eval()
        abs_err, correct, total = 0, 0, 0
        with torch.no_grad():
            for imgs, targets in val_loader:
                imgs, targets = imgs.to(device), targets.to(device)
                preds, _ = model(imgs)
                rounded = torch.round(torch.clamp(preds, 0, 4))
                correct += (rounded == targets).sum().item()
                abs_err += torch.abs(rounded - targets).sum().item()
                total += targets.size(0)
        
        print(f"Epoch {epoch+1} | Loss: {total_loss/len(train_loader):.4f} | Acc: {correct/total:.4f} | MAE: {abs_err/total:.4f}")

if __name__ == '__main__':
    df = pd.read_csv('data/train.csv')
    noise_pool = []
    noise_ids = df[df['label'] == 1]['id'].sample(50).values
    for nid in noise_ids:
        img = imread(os.path.join('data/train', nid))
        if len(img.shape) == 3:
            if img.shape[2] == 4: img = img[:, :, :3]
            img = rgb2gray(img)
        noise_pool.append(img)
        
    augmentor = SignalAugmentor(noise_pool)
    from sklearn.model_selection import train_test_split
    t_df, v_df = train_test_split(df, test_size=0.2, stratify=df['label'], random_state=42)
    
    train_ds = RFDataset(t_df, 'data/train', augmentor=augmentor)
    val_ds = RFDataset(v_df, 'data/train')
    
    train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=32, shuffle=False)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = OrdinalAsymmetricCNN()
    train_ordinal_model(model, train_loader, val_loader, epochs=10, device=device)
