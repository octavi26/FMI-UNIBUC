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
import sys
from model import V11Net
from sklearn.model_selection import KFold
from tqdm import tqdm

class RadioDatasetV11(Dataset):
    def __init__(self, df, img_dir, is_train=True):
        self.df = df
        self.img_dir = img_dir
        self.is_train = is_train
        
    def __len__(self): return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_id, label = row['id'], int(row['label'])
        is_pseudo = row.get('is_pseudo', 0)
        
        img_path = os.path.join(self.img_dir, img_id)
        if not os.path.exists(img_path):
            img_path = os.path.join('data/test', img_id)
            
        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        
        if self.is_train:
            image = np.roll(image, np.random.randint(-20, 20), axis=1)
            if np.random.rand() > 0.5: image = cv2.flip(image, 1)
                
        image = image.astype(np.float32) / 255.0
        ordinal_label = np.zeros(4, dtype=np.float32)
        for i in range(4):
            if label > (i + 1): ordinal_label[i] = 1
        
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)]), torch.tensor([float(is_pseudo)])

def focal_binary_cross_entropy(logits, targets, gamma=2):
    l = F.binary_cross_entropy_with_logits(logits, targets, reduction='none')
    p = torch.sigmoid(logits)
    p_t = p * targets + (1 - p) * (1 - targets)
    loss = l * ((1 - p_t) ** gamma)
    return loss.mean()

def train_fold(fold, train_df, val_df, img_dir, device, epochs=80):
    print(f"\n{'='*20} LOCAL V11 FOLD {fold} {'='*20}")
    train_loader = DataLoader(RadioDatasetV11(train_df, img_dir, True), batch_size=32, shuffle=True, pin_memory=True)
    val_loader = DataLoader(RadioDatasetV11(val_df, img_dir, False), batch_size=32, shuffle=False)
    
    model = V11Net().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=1e-3, epochs=epochs, steps_per_epoch=len(train_loader))
    
    scaler = torch.amp.GradScaler('cuda')
    swa_model = optim.swa_utils.AveragedModel(model); swa_start = 60
    
    best_acc = 0
    pbar = tqdm(range(epochs), desc=f"Fold {fold} Progress")
    
    for epoch in pbar:
        model.train()
        epoch_loss = 0
        for img, ord_target, reg_target, is_pseudo in train_loader:
            img, ord_target, reg_target, is_pseudo = img.to(device), ord_target.to(device), reg_target.to(device), is_pseudo.to(device)
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                ord_out, reg_out = model(img)
                weight = torch.where(is_pseudo > 0.5, 0.85, 1.0)
                loss_ord = focal_binary_cross_entropy(ord_out, ord_target)
                loss_reg = F.huber_loss(reg_out, reg_target)
                loss = (loss_ord + 0.5 * loss_reg) * weight.mean()
            scaler.scale(loss).backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer); scaler.update(); scheduler.step()
            epoch_loss += loss.item()
        
        if epoch >= swa_start: swa_model.update_parameters(model)
        
        if (epoch + 1) % 10 == 0 or epoch == 0:
            model.eval(); correct, total = 0, 0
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
                torch.save(model.state_dict(), f"v11_fold_{fold}_best.pth")
            print(f" Ep {epoch+1} | Acc: {acc:.4f} (Best: {best_acc:.4f})")
            
        pbar.set_postfix(loss=f"{epoch_loss/len(train_loader):.4f}", best_acc=f"{best_acc:.4f}")

    optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    swa_model.eval(); correct, total = 0, 0
    with torch.no_grad():
        for img, _, labels, _ in val_loader:
            img, labels = img.to(device), labels.to(device)
            ord_out, _ = swa_model(img)
            preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
            correct += (preds == labels.squeeze(-1)).sum().item(); total += labels.size(0)
    swa_acc = correct / total
    print(f"Fold {fold} | SWA Acc: {swa_acc:.4f}")
    torch.save(swa_model.module.state_dict(), f"v11_fold_{fold}_swa.pth")
    return max(best_acc, swa_acc)

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    df_base = pd.read_csv('data/train.csv'); df_base['is_pseudo'] = 0
    pseudo_df = pd.read_csv('submission.csv'); pseudo_df['is_pseudo'] = 1
    
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    fold_accs = []
    
    for fold, (t_idx, v_idx) in enumerate(kf.split(df_base)):
        train_df = pd.concat([df_base.iloc[t_idx], pseudo_df], ignore_index=True)
        val_df = df_base.iloc[v_idx]
        acc = train_fold(fold, train_df, val_df, 'data/train', device)
        fold_accs.append(acc)
        
    print(f"\nFinal V11 Local Mean CV: {np.mean(fold_accs):.4f}")

if __name__ == "__main__":
    main()
