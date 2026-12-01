import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import time
from torch.utils.data import TensorDataset, DataLoader

class AsymmetricCNN(nn.Module):
    def __init__(self, num_classes=5):
        super(AsymmetricCNN, self).__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0)),
            nn.BatchNorm2d(32), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(4, 1)),
            nn.Conv2d(32, 64, kernel_size=(5, 3), padding=(2, 1)),
            nn.BatchNorm2d(64), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 2)),
            nn.Conv2d(64, 128, kernel_size=(3, 3), padding=(1, 1)),
            nn.BatchNorm2d(128), nn.ReLU(),
            nn.MaxPool2d(kernel_size=(2, 2)),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Sequential(
            nn.Linear(128, 256), nn.ReLU(), nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = torch.flatten(x, 1)
        return self.classifier(x)

def predict(X_train, y_train, X_test, test_ids):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    X_train = torch.from_numpy(X_train).view(-1, 1, 128, 55).float()
    y_train = torch.from_numpy(y_train - 1).long()
    X_test_t = torch.from_numpy(X_test).view(-1, 1, 128, 55).float()
    
    train_ds = TensorDataset(X_train, y_train)
    train_loader = DataLoader(train_ds, batch_size=32, shuffle=True)
    
    model = AsymmetricCNN().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=5e-4, weight_decay=1e-2)
    criterion = nn.CrossEntropyLoss()
    
    epochs = 10
    start_time = time.time()
    for epoch in range(epochs):
        model.train()
        for i, (imgs, labels) in enumerate(train_loader):
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            logits = model(imgs)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            
            if (i + 1) % 50 == 0:
                elapsed = time.time() - start_time
                total_batches = epochs * len(train_loader)
                current_batch = epoch * len(train_loader) + (i + 1)
                percent = (current_batch / total_batches) * 100
                eta = (elapsed / current_batch) * (total_batches - current_batch)
                print(f"\rTraining CNN: {percent:6.2f}% | ETA: {eta:6.2f}s", end="")

    print("\nInference starting...")
    model.eval()
    preds = []
    with torch.no_grad():
        X_test_t = X_test_t.to(device)
        logits = model(X_test_t)
        preds = torch.argmax(logits, 1).cpu().numpy() + 1
        
    return list(zip(test_ids, preds.tolist()))
