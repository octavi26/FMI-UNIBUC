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
from sklearn.model_selection import train_test_split

# --- ARCHITECTURES ---

class Dense1DBlock(nn.Module):
    def __init__(self, in_channels, growth_rate=128):
        super(Dense1DBlock, self).__init__()
        self.bn1 = nn.BatchNorm1d(in_channels)
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, bias=False)
        self.bn2 = nn.BatchNorm1d(growth_rate)
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, bias=False)
    def forward(self, x):
        out = self.conv1(F.gelu(self.bn1(x)))
        out = self.conv2(F.gelu(self.bn2(out)))
        return torch.cat([x, out], 1)

class FinalBossNet(nn.Module):
    def __init__(self):
        super(FinalBossNet, self).__init__()
        self.stem2d = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=(7, 1), padding=(3, 0), bias=False),
            nn.BatchNorm2d(64), nn.GELU(),
            nn.Conv2d(64, 128, kernel_size=(1, 3), padding=(0, 1), bias=False),
            nn.BatchNorm2d(128), nn.GELU(),
            nn.MaxPool2d(kernel_size=(1, 2))
        )
        self.v_attn = nn.Sequential(nn.Linear(27, 64), nn.ReLU(), nn.Linear(64, 1), nn.Sigmoid())
        self.dense_init = nn.Conv1d(128, 128, kernel_size=3, padding=1)
        self.block1 = Dense1DBlock(128, 128)
        self.block2 = Dense1DBlock(256, 128)
        self.avgpool = nn.AdaptiveAvgPool1d(1)
        self.classifier = nn.Linear(384, 5)
    def forward(self, x):
        x = self.stem2d(x)
        attn = self.v_attn(x).squeeze(-1)
        x = torch.mean(x, dim=-1) * attn
        x = self.dense_init(x)
        x = self.block1(x)
        x = self.block2(x)
        x = self.avgpool(x).squeeze(-1)
        return self.classifier(x)

class SENet(nn.Module):
    def __init__(self):
        super(SENet, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3),
            nn.BatchNorm2d(64), nn.GELU(),
            nn.MaxPool2d(3, 2, 1),
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128), nn.GELU(),
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256), nn.GELU(),
            nn.AdaptiveAvgPool2d(1)
        )
        self.classifier = nn.Linear(256, 5)
    def forward(self, x):
        x = self.features(x).view(x.size(0), -1)
        return self.classifier(x)

# --- TRAINING ---

class RadioDataset(Dataset):
    def __init__(self, df, img_dir, augment=False):
        self.df = df
        self.img_dir = img_dir
        self.augment = augment
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = int(self.df.iloc[idx, 1])
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        if self.augment:
            if np.random.rand() > 0.5: image = np.roll(image, np.random.randint(-15, 15), axis=0)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(label-1, dtype=torch.long)

def train_one(model, train_loader, val_loader, device, name, epochs=100):
    print(f"\n--- Starting {name} ---")
    optimizer = optim.AdamW(model.parameters(), lr=0.0008, weight_decay=0.02)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    scaler = torch.amp.GradScaler('cuda')
    
    best_acc = 0
    start_time = time.time()
    
    for epoch in range(epochs):
        model.train()
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                loss = criterion(model(images), labels)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        scheduler.step()
        
        # Validation every 5 epochs or last
        if (epoch + 1) % 10 == 0 or epoch == 0 or (epoch + 1) == epochs:
            model.eval()
            correct, total = 0, 0
            with torch.no_grad():
                for images, labels in val_loader:
                    images, labels = images.to(device), labels.to(device)
                    outputs = model(images)
                    preds = torch.argmax(outputs, dim=1)
                    correct += (preds == labels).sum().item()
                    total += labels.size(0)
            acc = correct / total
            if acc > best_acc:
                best_acc = acc
                torch.save(model.state_dict(), f"best_{name}.pth")
            
            elapsed = time.time() - start_time
            print(f"Epoch {epoch+1}/{epochs} | Acc: {acc:.4f} (Best: {best_acc:.4f}) | Time: {int(elapsed)}s")

def run_ensemble(data_csv, train_dir):
    device = torch.device("cuda")
    df = pd.read_csv(data_csv)
    train_df, val_df = train_test_split(df, test_size=0.15, random_state=42)
    train_loader = DataLoader(RadioDataset(train_df, train_dir, augment=True), batch_size=128, shuffle=True)
    val_loader = DataLoader(RadioDataset(val_df, train_dir, augment=False), batch_size=128, shuffle=False)
    
    m1 = FinalBossNet().to(device)
    m2 = SENet().to(device)
    
    train_one(m1, train_loader, val_loader, device, "final_boss", epochs=100)
    train_one(m2, train_loader, val_loader, device, "senet", epochs=100)
    
    # ENSEMBLE EVALUATION
    m1.load_state_dict(torch.load("best_final_boss.pth"))
    m2.load_state_dict(torch.load("best_senet.pth"))
    m1.eval(); m2.eval()
    
    correct, total = 0, 0
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            out1 = F.softmax(m1(images), dim=1)
            out2 = F.softmax(m2(images), dim=1)
            avg_out = (out1 + out2) / 2
            preds = torch.argmax(avg_out, dim=1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)
    
    print(f"\nFINAL ENSEMBLE ACCURACY: {correct/total:.4f}")

if __name__ == "__main__":
    run_ensemble('data/train.csv', 'data/train')
