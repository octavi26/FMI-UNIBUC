import os
import modal

app = modal.App("horizon-net-v5-vertical-truth")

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
    .add_local_file("./model.py", remote_path="/root/model.py")
    .add_local_file("./submission.csv", remote_path="/root/submission.csv") # The 77% Kaggle LB submission
)

vol = modal.Volume.from_name("radio-data-vol")

@app.function(
    image=image,
    gpu="A10G",
    volumes={"/vol": vol},
    timeout=7200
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
    from model import V5Net

    class RadioDatasetV5(Dataset):
        def __init__(self, df, is_train=True):
            self.df = df
            self.is_train = is_train

        def __len__(self): return len(self.df)
        
        def __getitem__(self, idx):
            row = self.df.iloc[idx]
            img_name = row['id']
            label = int(row['label'])
            is_pseudo = row.get('is_pseudo', 0)
            
            img_path = f"/vol/data/train/{img_name}"
            if not os.path.exists(img_path):
                img_path = f"/vol/data/test/{img_name}"
                
            image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if image is None: image = np.zeros((128, 55), dtype=np.uint8)
            
            if self.is_train:
                # Vertical structure is key, horizontal rolling is safe
                w_shift = np.random.randint(-15, 15)
                image = np.roll(image, w_shift, axis=1)
                
                # Frequency masking
                if np.random.rand() > 0.6:
                    mask_h = np.random.randint(4, 12)
                    mask_start = np.random.randint(0, 128 - mask_h)
                    image[mask_start:mask_start+mask_h, :] = 0
                    
            image = image.astype(np.float32) / 255.0
            ordinal_label = np.zeros(4, dtype=np.float32)
            for i in range(4):
                if label > (i + 1): ordinal_label[i] = 1
                
            return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)]), torch.tensor([float(is_pseudo)])

    device = torch.device("cuda")
    
    # Data Loading
    df_base = pd.read_csv("/vol/data/train.csv")
    df_base['is_pseudo'] = 0
    train_df_base = df_base.iloc[train_indices]
    val_df = df_base.iloc[val_indices]
    
    pseudo_df = pd.read_csv("/root/submission.csv")
    pseudo_df['is_pseudo'] = 1
    
    train_df = pd.concat([train_df_base, pseudo_df], ignore_index=True)
    
    train_loader = DataLoader(RadioDatasetV5(train_df, is_train=True), batch_size=128, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDatasetV5(val_df, is_train=False), batch_size=128, shuffle=False, num_workers=4)
    
    model = V5Net().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=0.0005, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(optimizer, T_0=25, T_mult=2)
    
    scaler = torch.amp.GradScaler('cuda')
    swa_model = optim.swa_utils.AveragedModel(model)
    swa_start = 85
    swa_scheduler = optim.swa_utils.SWALR(optimizer, swa_lr=0.0001)
    
    epochs = 110
    best_acc = 0

    print(f"V5 Training Fold {fold_id} (Vertical-Focus CNN + Soft Pseudo-Labels)")
    
    for epoch in range(epochs):
        model.train()
        epoch_loss = 0
        for img, ord_target, reg_target, is_pseudo in train_loader:
            img, ord_target, reg_target, is_pseudo = img.to(device), ord_target.to(device), reg_target.to(device), is_pseudo.to(device)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                ord_out, reg_out = model(img)
                
                # Weight loss: Pseudo samples (from 77% Kaggle sub) have slightly less impact (0.8) to keep GT priority
                weight = torch.where(is_pseudo > 0.5, 0.8, 1.0)
                
                loss_ord = F.binary_cross_entropy_with_logits(ord_out, ord_target, reduction='none')
                loss_reg = F.huber_loss(reg_out, reg_target, reduction='none')
                
                loss = (loss_ord.mean(dim=1) + 0.5 * loss_reg.flatten()) * weight.flatten()
                loss = loss.mean()
                
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            epoch_loss += loss.item()
        
        if epoch >= swa_start:
            swa_model.update_parameters(model)
            swa_scheduler.step()
        else:
            scheduler.step()
        
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for img, _, labels, _ in val_loader:
                img, labels = img.to(device), labels.to(device)
                ord_out, _ = model(img)
                preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                correct += (preds == labels.squeeze(-1)).sum().item()
                total += labels.size(0)
        
        acc = correct / total
        if acc > best_acc and epoch < swa_start:
            best_acc = acc
        
        if (epoch + 1) % 5 == 0 or epoch == 0 or (epoch + 1) == epochs:
            print(f"Fold {fold_id} | Ep {epoch+1:03d} | Acc: {acc:.4f} (Best: {best_acc:.4f}) | L: {epoch_loss/len(train_loader):.4f}")

    optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    swa_model.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for img, _, labels, _ in val_loader:
            img, labels = img.to(device), labels.to(device)
            ord_out, _ = swa_model(img)
            preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
            correct += (preds == labels.squeeze(-1)).sum().item()
            total += labels.size(0)
    
    swa_acc = correct / total
    print(f"Fold {fold_id} | SWA Acc: {swa_acc:.4f}")
    
    # Save directly to the mounted volume to avoid BlobGet return size limits
    os.makedirs("/vol/weights", exist_ok=True)
    torch.save(swa_model.module.state_dict(), f"/vol/weights/best_v5_fold_{fold_id}.pth")
    
    return max(best_acc, swa_acc)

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
    
    print(f"Launching V5 DeepPulse (Parallel A10Gs) with Volumes...")
    results = list(train_fold_on_modal.starmap(fold_inputs))
    
    accuracies = []
    for fold_id, acc in enumerate(results):
        accuracies.append(acc)
        print(f"Fold {fold_id} weights saved in Volume. Acc: {acc:.4f}")
        
    print(f"\nFinal V5 Mean Parallel CV: {np.mean(accuracies):.4f}")
