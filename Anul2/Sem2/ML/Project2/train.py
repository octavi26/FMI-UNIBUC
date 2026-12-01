import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
import numpy as np
from PIL import Image
from torch.utils.data import Dataset, DataLoader, random_split
from scipy.ndimage import gaussian_filter

class SpectrogramDataset(Dataset):
    def __init__(self, csv_file, img_dir):
        self.df = pd.read_csv(csv_file)
        self.img_dir = img_dir

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = f"{self.img_dir}/{row.iloc[0]}"
        raw = np.array(Image.open(img_path).convert('L'), dtype=np.float32)
        
        proc = np.log1p(raw)
        proc = proc - gaussian_filter(proc, sigma=2)
        proc = (proc - np.mean(proc)) / (np.std(proc) + 1e-7)
        
        hist, _ = np.histogram(proc, bins=256, density=True)
        hist = hist + 1e-7
        entropy = -np.sum(hist * np.log2(hist))
        max_var = np.max(np.var(proc, axis=1))
        energy = np.sum(np.square(proc))
        
        img_tensor = torch.from_numpy(proc).unsqueeze(0)
        feat_tensor = torch.tensor([entropy, max_var, energy], dtype=torch.float32)
        label = torch.tensor(row.iloc[1] - 1, dtype=torch.float32)
        
        return img_tensor, feat_tensor, label

class SignalFusionNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(1, 7), padding=(0, 3)),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=(1, 4)),
            nn.Conv2d(32, 64, kernel_size=(1, 5), padding=(0, 2)),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((16, 1))
        )
        self.fusion_head = nn.Sequential(
            nn.Linear(64 * 16 + 3, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 1)
        )

    def forward(self, x, f):
        x = self.cnn(x)
        x = torch.flatten(x, 1)
        return self.fusion_head(torch.cat([x, f], dim=1)).squeeze()

def execute_pipeline(data_csv, img_dir, epochs=25, batch_size=64, lr=1e-3):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    full_ds = SpectrogramDataset(data_csv, img_dir)
    train_size = int(0.8 * len(full_ds))
    val_size = len(full_ds) - train_size
    train_ds, val_ds = random_split(full_ds, [train_size, val_size])
    
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=0)
    
    model = SignalFusionNet().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=lr)
    criterion = nn.SmoothL1Loss()
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for x, f, y in train_loader:
            x, f, y = x.to(device), f.to(device), y.to(device)
            optimizer.zero_grad()
            preds = model(x, f)
            loss = criterion(preds, y)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
            
        model.eval()
        val_loss, correct, total = 0, 0, 0
        with torch.no_grad():
            for x, f, y in val_loader:
                x, f, y = x.to(device), f.to(device), y.to(device)
                preds = model(x, f)
                val_loss += criterion(preds, y).item()
                rounded = torch.clamp(torch.round(preds), 0, 4)
                correct += (rounded == y).sum().item()
                total += y.size(0)
        
        avg_train = train_loss / len(train_loader)
        avg_val = val_loss / len(val_loader)
        acc = correct / total
        print(f"Epoch {epoch+1:02d} | Train Loss: {avg_train:.4f} | Val Loss: {avg_val:.4f} | Val Acc: {acc:.4f}")

if __name__ == "__main__":
    execute_pipeline("data/train.csv", "data/train")
