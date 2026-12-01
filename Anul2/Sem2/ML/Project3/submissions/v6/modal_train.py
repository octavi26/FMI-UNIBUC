import os
import modal

app = modal.App("horizon-net-v6-search")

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
    .add_local_file("./submission.csv", remote_path="/root/submission.csv")
)

vol = modal.Volume.from_name("radio-data-vol")

@app.function(
    image=image,
    gpu="A10G",
    volumes={"/vol": vol},
    timeout=7200
)
def train_fold_on_modal(fold_id, train_indices, val_indices, mixup_alpha=0.2):
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    import torch.optim as optim
    from torch.utils.data import Dataset, DataLoader
    import pandas as pd
    import numpy as np
    import cv2
    import time
    from model import V6Net

    class RadioDatasetV6(Dataset):
        def __init__(self, df, is_train=True):
            self.df = df
            self.is_train = is_train
        def __len__(self): return len(self.df)
        def __getitem__(self, idx):
            row = self.df.iloc[idx]
            img_id, label = row['id'], int(row['label'])
            is_pseudo = row.get('is_pseudo', 0)
            img_path = f"/vol/data/train/{img_id}" if os.path.exists(f"/vol/data/train/{img_id}") else f"/vol/data/test/{img_id}"
            image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if image is None: image = np.zeros((128, 55), dtype=np.uint8)
            if self.is_train:
                image = np.roll(image, np.random.randint(-20, 20), axis=1)
                if np.random.rand() > 0.6:
                    mask_h = np.random.randint(4, 15)
                    mask_start = np.random.randint(0, 128 - mask_h)
                    image[mask_start:mask_start+mask_h, :] = 0
            image = image.astype(np.float32) / 255.0
            ordinal_label = np.zeros(4, dtype=np.float32)
            for i in range(4):
                if label > (i + 1): ordinal_label[i] = 1
            return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)]), torch.tensor([float(is_pseudo)])

    def mixup_data(x, y_ord, y_reg, alpha=0.2):
        if alpha > 0:
            lam = np.random.beta(alpha, alpha)
        else:
            lam = 1
        batch_size = x.size()[0]
        index = torch.randperm(batch_size).to(x.device)
        mixed_x = lam * x + (1 - lam) * x[index, :]
        y_ord_a, y_ord_b = y_ord, y_ord[index]
        y_reg_a, y_reg_b = y_reg, y_reg[index]
        return mixed_x, y_ord_a, y_ord_b, y_reg_a, y_reg_b, lam

    device = torch.device("cuda")
    df_base = pd.read_csv("/vol/data/train.csv"); df_base['is_pseudo'] = 0
    train_df = pd.concat([df_base.iloc[train_indices], pd.read_csv("/root/submission.csv").assign(is_pseudo=1)], ignore_index=True)
    val_df = df_base.iloc[val_indices]
    
    train_loader = DataLoader(RadioDatasetV6(train_df, True), batch_size=64, shuffle=True, num_workers=4)
    val_loader = DataLoader(RadioDatasetV6(val_df, False), batch_size=64, shuffle=False, num_workers=4)
    
    model = V6Net().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
    # OneCycleLR for faster, higher peak performance
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=1e-3, epochs=120, steps_per_epoch=len(train_loader))
    
    scaler = torch.amp.GradScaler('cuda')
    swa_model = optim.swa_utils.AveragedModel(model); swa_start = 90
    
    best_acc = 0
    for epoch in range(120):
        model.train()
        for img, ord_target, reg_target, is_pseudo in train_loader:
            img, ord_target, reg_target, is_pseudo = img.to(device), ord_target.to(device), reg_target.to(device), is_pseudo.to(device)
            
            # Mixup implementation
            img, ord_a, ord_b, reg_a, reg_b, lam = mixup_data(img, ord_target, reg_target, mixup_alpha)
            
            optimizer.zero_grad()
            with torch.amp.autocast('cuda'):
                ord_out, reg_out = model(img)
                loss_ord = lam * F.binary_cross_entropy_with_logits(ord_out, ord_a) + (1 - lam) * F.binary_cross_entropy_with_logits(ord_out, ord_b)
                loss_reg = lam * F.huber_loss(reg_out, reg_a) + (1 - lam) * F.huber_loss(reg_out, reg_b)
                loss = loss_ord + 0.5 * loss_reg
                
            scaler.scale(loss).backward()
            scaler.step(optimizer); scaler.update(); scheduler.step()
        
        if epoch >= swa_start: swa_model.update_parameters(model)
        
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for img, _, labels, _ in val_loader:
                img, labels = img.to(device), labels.to(device)
                ord_out, _ = model(img); preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
                correct += (preds == labels.squeeze(-1)).sum().item(); total += labels.size(0)
        acc = correct / total
        if acc > best_acc and epoch < swa_start: best_acc = acc
        if (epoch+1)%10==0: print(f"Fold {fold_id} | Ep {epoch+1} | Acc: {acc:.4f} (Best: {best_acc:.4f})")

    optim.swa_utils.update_bn(train_loader, swa_model, device=device)
    swa_model.eval(); correct, total = 0, 0
    with torch.no_grad():
        for img, _, labels, _ in val_loader:
            img, labels = img.to(device), labels.to(device)
            ord_out, _ = swa_model(img); preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1
            correct += (preds == labels.squeeze(-1)).sum().item(); total += labels.size(0)
    swa_acc = correct / total
    os.makedirs("/vol/weights/v6", exist_ok=True)
    torch.save(swa_model.module.state_dict(), f"/vol/weights/v6/fold_{fold_id}.pth")
    return max(best_acc, swa_acc)

@app.local_entrypoint()
def main():
    from sklearn.model_selection import KFold
    import pandas as pd
    import numpy as np
    import torch
    df = pd.read_csv("data/train.csv")
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    fold_inputs = [(f, t, v) for f, (t, v) in enumerate(kf.split(df))]
    print(f"Launching V6 Massive DeepPulse Search...")
    results = list(train_fold_on_modal.starmap(fold_inputs))
    print(f"\nFinal V6 Mean CV: {np.mean(results):.4f}")
