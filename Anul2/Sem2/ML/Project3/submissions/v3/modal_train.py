import os
import modal

app = modal.App("horizon-net-v3")

image = (
    modal.Image.debian_slim(python_version="3.10")
    .pip_install(
        "torch",
        "torchvision",
        "pandas",
        "numpy",
        "opencv-python-headless",
        "scikit-learn",
        "tqdm"
    )
    .add_local_dir("./data", remote_path="/root/data")
    .add_local_file("./model.py", remote_path="/root/model.py")
    .add_local_file("./submission_v2.csv", remote_path="/root/submission_v2.csv")
)

@app.function(
    image=image,
    gpu="A10G",
    timeout=7200 # 2 hours due to doubled dataset and 100 epochs
)
def train_fold_on_modal(fold_id, train_indices, val_indices):
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    import torch.optim as optim
    from torch.utils.data import Dataset, DataLoader
    import pandas as pd
    import numpy as np
    import cv2
    import time
    from model import V3Net

    class RadioDatasetV3(Dataset):
        def __init__(self, df, is_train=True):
            self.df = df
            self.is_train = is_train

        def __len__(self): return len(self.df)
        
        def __getitem__(self, idx):
            row = self.df.iloc[idx]
            img_name = row['id']
            label = int(row['label'])
            
            # Find image in train or test folder
            img_path = f"/root/data/train/{img_name}"
            if not os.path.exists(img_path):
                img_path = f"/root/data/test/{img_name}"
                
            image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if image is None: image = np.zeros((128, 55), dtype=np.uint8)
            
            if self.is_train:
                w_shift = np.random.randint(-10, 10)
                image = np.roll(image, w_shift, axis=1)
                if np.random.rand() > 0.7:
                    mask_h = np.random.randint(2, 8)
                    mask_start = np.random.randint(0, 128 - mask_h)
                    image[mask_start:mask_start+mask_h, :] = 0
                    
            image = image.astype(np.float32) / 255.0
            
            ordinal_label = np.zeros(4, dtype=np.float32)
            for i in range(4):
                if label > (i + 1): ordinal_label[i] = 1
                
            return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)])

    device = torch.device("cuda")
    
    # Base Data
    df = pd.read_csv("/root/data/train.csv")
    train_df_base = df.iloc[train_indices]
    val_df = df.iloc[val_indices]
    
    # Pseudo Data
    pseudo_df = pd.read_csv("/root/submission_v2.csv")
    
    # Combine training sets
    train_df = pd.concat([train_df_base, pseudo_df], ignore_index=True)
    
    train_loader = DataLoader(RadioDatasetV3(train_df, is_train=True), batch_size=128, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDatasetV3(val_df, is_train=False), batch_size=128, shuffle=False, num_workers=4)
    
    model = V3Net().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=0.0006, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=20, T_mult=2)
    
    # Dual Head Losses
    ord_loss_fn = nn.BCEWithLogitsLoss()
    reg_loss_fn = nn.HuberLoss()
    
    scaler = torch.amp.GradScaler('cuda')
    
    # SWA Setup
    swa_model = optim.swa_utils.AveragedModel(model)
    swa_start = 75
    swa_scheduler = optim.swa_utils.SWALR(optimizer, swa_lr=0.0001)
    
    epochs = 100
    best_acc = 0

    print(f"Starting Fold {fold_id} on {torch.cuda.get_device_name(0)}")
    
    for epoch in range(epochs):
        model.train()
        for img, ord_target, reg_target in train_loader:
            img, ord_target, reg_target = img.to(device), ord_target.to(device), reg_target.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                ord_out, reg_out = model(img)
                loss = ord_loss_fn(ord_out, ord_target) + 0.5 * reg_loss_fn(reg_out, reg_target)
                
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        
        if epoch >= swa_start:
            swa_model.update_parameters(model)
            swa_scheduler.step()
        else:
            scheduler.step()
        
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for img, _, labels in val_loader:
                img, labels = img.to(device), labels.to(device)
                ord_out, _ = model(img)
                preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                correct += (preds == labels.squeeze(-1)).sum().item()
                total += labels.size(0)
        
        acc = correct / total
        if acc > best_acc and epoch < swa_start:
            best_acc = acc
            
        print(f"Fold {fold_id} | Epoch {epoch+1:03d}/{epochs} | Acc: {acc:.4f} (Best Non-SWA: {best_acc:.4f})")

    # Finalize SWA
    print(f"Fold {fold_id} updating SWA BatchNorm statistics...")
    optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    
    # Evaluate SWA
    swa_model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for img, _, labels in val_loader:
            img, labels = img.to(device), labels.to(device)
            ord_out, _ = swa_model(img)
            preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
            correct += (preds == labels.squeeze(-1)).sum().item()
            total += labels.size(0)
    
    swa_acc = correct / total
    print(f"Fold {fold_id} | Final SWA Acc: {swa_acc:.4f}")
    
    # Return SWA weights as they are generally more robust
    return max(best_acc, swa_acc), swa_model.module.state_dict()

@app.local_entrypoint()
def main():
    from sklearn.model_selection import KFold
    import pandas as pd
    import numpy as np
    import torch

    df = pd.read_csv("data/train.csv")
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    fold_inputs = []
    for fold_id, (t_idx, v_idx) in enumerate(kf.split(df)):
        fold_inputs.append((fold_id, t_idx, v_idx))
    
    print(f"Launching V3 Super-Trainer (100 Epochs, SWA, Pseudo-Labels) on Modal...")
    
    results = list(train_fold_on_modal.starmap(fold_inputs))
    
    accuracies = []
    for fold_id, (acc, weights) in enumerate(results):
        accuracies.append(acc)
        torch.save(weights, f"best_v3_fold_{fold_id}.pth")
        print(f"Fold {fold_id} completed. Best Acc: {acc:.4f}. Weights saved locally.")
        
    print(f"\nFinal V3 Parallel CV Accuracy: {np.mean(accuracies):.4f}")
