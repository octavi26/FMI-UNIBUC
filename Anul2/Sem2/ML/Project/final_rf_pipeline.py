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

class EmpiricalAugmentor:
    def __init__(self, df, img_dir):
        self.img_dir = img_dir
        self.noise_pool = self._load_pool(df[df['label'] == 1], 100)
        self.templates = self._extract_templates(df[df['label'] == 2], 200)

    def _load_pool(self, sub_df, n):
        pool = []
        for id in sub_df['id'].sample(min(n, len(sub_df))).values:
            img = imread(os.path.join(self.img_dir, id))
            if len(img.shape) == 3: img = rgb2gray(img[:,:,:3])
            pool.append(img.astype(np.float32))
        return pool

    def _extract_templates(self, sub_df, n):
        templates = []
        for id in sub_df['id'].sample(min(n, len(sub_df))).values:
            img = imread(os.path.join(self.img_dir, id))
            if len(img.shape) == 3: img = rgb2gray(img[:,:,:3])
            img = img.astype(np.float32)
            col_sums = np.sum(img, axis=0)
            center = np.argmax(col_sums)
            x1, x2 = max(0, center-3), min(img.shape[1], center+4)
            templates.append(img[:, x1:x2])
        return templates

    def synthesize(self, n_signals):
        bg = self.noise_pool[np.random.randint(len(self.noise_pool))].copy()
        h, w = bg.shape
        for _ in range(n_signals):
            temp = self.templates[np.random.randint(len(self.templates))]
            th, tw = temp.shape
            x_pos = np.random.randint(0, w - tw)
            bg[:, x_pos:x_pos+tw] = np.maximum(bg[:, x_pos:x_pos+tw], temp)
        return bg

class RFSignalDataset(Dataset):
    def __init__(self, df, img_dir, augmentor=None, synth_prob=0.5):
        self.df = df
        self.img_dir = img_dir
        self.augmentor = augmentor
        self.synth_prob = synth_prob

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        if self.augmentor and np.random.rand() < self.synth_prob:
            n = np.random.randint(1, 5)
            img = self.augmentor.synthesize(n)
            label = float(n)
        else:
            row = self.df.iloc[idx]
            img = imread(os.path.join(self.img_dir, row['id']))
            if len(img.shape) == 3: img = rgb2gray(img[:,:,:3])
            img = img.astype(np.float32)
            label = float(row['label'] - 1)

        img = np.log1p(img)
        img = (img - np.mean(img)) / (np.std(img) + 1e-6)
        return torch.from_numpy(img).unsqueeze(0).float(), torch.tensor([label]).float()

class AsymmetricXDefender(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=(7, 1), padding=(3, 0)),
            nn.BatchNorm2d(64), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 1)),
            nn.Conv2d(64, 128, kernel_size=(5, 3), padding=(2, 1)),
            nn.BatchNorm2d(128), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 1)),
            nn.Conv2d(128, 256, kernel_size=(3, 3), padding=(1, 1)),
            nn.BatchNorm2d(256), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 1)),
            nn.AdaptiveAvgPool2d((1, 55))
        )
        self.regressor = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256 * 55, 512),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(512, 1)
        )

    def forward(self, x):
        x = self.features(x)
        return self.regressor(x)

def train(model, train_loader, val_loader, epochs=15, device='cuda'):
    model.to(device)
    optimizer = optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    criterion = nn.SmoothL1Loss()
    
    for epoch in range(epochs):
        model.train()
        t0 = time.time()
        for i, (imgs, targets) in enumerate(train_loader):
            imgs, targets = imgs.to(device), targets.to(device)
            optimizer.zero_grad()
            preds = model(imgs)
            loss = criterion(preds, targets)
            loss.backward()
            optimizer.step()
            if i % 20 == 0:
                print(f"\rEpoch {epoch+1} | Loss: {loss.item():.4f}", end="")
        
        scheduler.step()
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, targets in val_loader:
                imgs, targets = imgs.to(device), targets.to(device)
                preds = model(imgs)
                rounded = torch.round(torch.clamp(preds, 0, 4))
                correct += (rounded == targets).sum().item()
                total += targets.size(0)
        
        print(f"\nVal Acc: {correct/total:.4f} | LR: {scheduler.get_last_lr()[0]:.6f} | Time: {time.time()-t0:.2f}s")

if __name__ == '__main__':
    df = pd.read_csv('data/train.csv')
    from sklearn.model_selection import train_test_split
    t_df, v_df = train_test_split(df, test_size=0.2, stratify=df['label'], random_state=42)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    augmentor = EmpiricalAugmentor(t_df, 'data/train')
    
    train_ds = RFSignalDataset(t_df, 'data/train', augmentor=augmentor)
    val_ds = RFSignalDataset(v_df, 'data/train')
    
    train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=32, shuffle=False)
    
    model = AsymmetricXDefender()
    train(model, train_loader, val_loader, epochs=10, device=device)
