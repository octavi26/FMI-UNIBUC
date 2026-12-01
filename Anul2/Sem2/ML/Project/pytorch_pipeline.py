import os
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from torch.utils.data import Dataset, DataLoader
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.ndimage import gaussian_filter

class RFSignalDataset(Dataset):
    def __init__(self, df, img_dir, transform=None):
        self.df = df
        self.img_dir = img_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = os.path.join(self.img_dir, row['id'])
        img = imread(img_path)
        
        if len(img.shape) == 3:
            if img.shape[2] == 4: img = img[:, :, :3]
            img = rgb2gray(img)
            
        img = np.log10(img.astype(np.float32) + 1.0)
        bg = gaussian_filter(img, sigma=5)
        img = img - bg
        img = (img - np.mean(img)) / (np.std(img) + 1e-6)
        
        tensor = torch.from_numpy(img).unsqueeze(0).float()
        label = torch.tensor(row['label'] - 1).long()
        return tensor, label, row['id']

class AsymmetricCNN(nn.Module):
    def __init__(self, num_classes=5):
        super(AsymmetricCNN, self).__init__()
        
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0)),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=(4, 1)),
            
            nn.Conv2d(32, 64, kernel_size=(5, 3), padding=(2, 1)),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 2)),
            
            nn.Conv2d(64, 128, kernel_size=(3, 3), padding=(1, 1)),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 2)),
            
            nn.Conv2d(128, 256, kernel_size=(3, 3), padding=(1, 1)),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        
        self.fc = nn.Sequential(
            nn.Linear(256, 512),
            nn.ReLU(),
            nn.Dropout(0.4)
        )
        
        self.classifier = nn.Linear(512, num_classes)

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        embedding = self.fc(x)
        logits = self.classifier(embedding)
        return logits, embedding

def train_model(model, train_loader, val_loader, epochs=10, device='cuda'):
    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    
    for epoch in range(epochs):
        model.train()
        train_loss = 0
        for i, (imgs, labels, _) in enumerate(train_loader):
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            logits, _ = model(imgs)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
            
            if (i + 1) % 10 == 0:
                print(f"\rEpoch {epoch+1}/{epochs} | Batch {i+1}/{len(train_loader)} | Loss: {loss.item():.4f}", end="")
        
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, labels, _ in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                logits, _ = model(imgs)
                preds = torch.argmax(logits, 1)
                total += labels.size(0)
                correct += (preds == labels).sum().item()
        
        print(f"\nVal Acc: {100 * correct / total:.2f}%")

def extract_embeddings(model, loader, device='cuda'):
    model.eval()
    model.to(device)
    all_embeddings = []
    all_labels = []
    all_ids = []
    
    with torch.no_grad():
        for imgs, labels, ids in loader:
            imgs = imgs.to(device)
            _, embedding = model(imgs)
            all_embeddings.append(embedding.cpu().numpy())
            all_labels.append(labels.numpy())
            all_ids.extend(ids)
            
    embeddings = np.concatenate(all_embeddings, axis=0)
    labels = np.concatenate(all_labels, axis=0)
    
    np.save('embeddings.npy', embeddings)
    np.save('labels.npy', labels)
    return embeddings, labels, all_ids

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    from sklearn.model_selection import train_test_split
    t_df, v_df = train_test_split(train_df, test_size=0.2, stratify=train_df['label'], random_state=42)
    
    train_ds = RFSignalDataset(t_df, 'data/train')
    val_ds = RFSignalDataset(v_df, 'data/train')
    
    train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=32, shuffle=False)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = AsymmetricCNN()
    
    train_model(model, train_loader, val_loader, epochs=5, device=device)
    extract_embeddings(model, val_loader, device=device)
