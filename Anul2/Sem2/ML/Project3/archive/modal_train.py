import modal
import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
from sklearn.model_selection import train_test_split

# Define the image and include your local data directory directly
image = (
    modal.Image.debian_slim()
    .pip_install("torch", "torchvision", "pandas", "numpy", "opencv-python-headless", "scikit-learn")
    .add_local_dir("./data", remote_path="/root/data")
)

app = modal.App("radio-signal-regression")

class RadioSignalCNN(nn.Module):
    def __init__(self):
        super(RadioSignalCNN, self).__init__()
        # Input: (1, 128, 55)
        # Using 7x1 kernels to capture vertical context as suggested
        self.conv1 = nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0))
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=(7, 1), padding=(3, 0))
        self.bn2 = nn.BatchNorm2d(64)
        self.pool1 = nn.MaxPool2d(kernel_size=(2, 1))
        
        self.conv3 = nn.Conv2d(64, 128, kernel_size=(3, 3), padding=(1, 1))
        self.bn3 = nn.BatchNorm2d(128)
        self.conv4 = nn.Conv2d(128, 128, kernel_size=(3, 3), padding=(1, 1))
        self.bn4 = nn.BatchNorm2d(128)
        self.pool2 = nn.MaxPool2d(2)
        
        self.conv5 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.bn5 = nn.BatchNorm2d(256)
        self.global_pool = nn.AdaptiveAvgPool2d(1)
        
        self.fc1 = nn.Linear(256, 128)
        self.dropout = nn.Dropout(0.3)
        self.fc2 = nn.Linear(128, 1)

    def forward(self, x):
        x = torch.relu(self.bn1(self.conv1(x)))
        x = torch.relu(self.bn2(self.conv2(x)))
        x = self.pool1(x)
        x = torch.relu(self.bn3(self.conv3(x)))
        x = torch.relu(self.bn4(self.conv4(x)))
        x = self.pool2(x)
        x = torch.relu(self.bn5(self.conv5(x)))
        x = self.global_pool(x)
        x = x.view(x.size(0), -1)
        x = torch.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)
        return x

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

@app.function(
    gpu="T4",
    timeout=3600,
    image=image
)
def train(lr=0.001, batch_size=64, epochs=30):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training with lr={lr}, batch_size={batch_size} on {device}")
    
    df = pd.read_csv("/root/data/train.csv")
    train_df, val_df = train_test_split(df, test_size=0.20, random_state=42)
    
    train_dataset = RadioDataset(train_df, "/root/data/train")
    val_dataset = RadioDataset(val_df, "/root/data/train")
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    model = RadioSignalCNN().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)
    
    best_acc = 0
    for epoch in range(epochs):
        model.train()
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            
        model.eval()
        all_preds = []
        all_labels = []
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                all_preds.extend(outputs.cpu().numpy().flatten())
                all_labels.extend(labels.cpu().numpy().flatten())
        
        preds_rounded = np.round(np.clip(all_preds, 1, 5))
        acc = np.mean(preds_rounded == all_labels)
        print(f"Epoch {epoch+1}: Val Accuracy = {acc:.4f}")
        best_acc = max(best_acc, acc)
        
    return best_acc

@app.local_entrypoint()
def main():
    # Run 10 parallel experiments with different learning rates
    lrs = [0.005, 0.002, 0.001, 0.0008, 0.0005, 0.0003, 0.0001, 0.00008, 0.00005, 0.00001]
    results = list(train.map(lrs))
    for lr, acc in zip(lrs, results):
        print(f"LR: {lr} -> Best Val Accuracy: {acc:.4f}")
    print(f"Overall Best Accuracy: {max(results):.4f}")
