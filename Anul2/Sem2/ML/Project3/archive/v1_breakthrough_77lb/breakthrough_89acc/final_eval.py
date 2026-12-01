import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
from model import DenseHybridNet
from sklearn.model_selection import train_test_split

class RadioDataset(Dataset):
    def __init__(self, df, img_dir):
        self.df = df
        self.img_dir = img_dir
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        label = int(self.df.iloc[idx, 1])
        if image is None: image = np.zeros((128, 55), dtype=np.uint8)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(label-1, dtype=torch.long)

def run_super_ensemble(data_csv, train_dir):
    device = torch.device("cuda")
    df = pd.read_csv(data_csv)
    # We use the same random seed 42 to ensure our val_df is truly unseen if we were only using 1 fold, 
    # but here we can just use a dedicated holdout for the final report.
    _, val_df = train_test_split(df, test_size=0.15, random_state=42)
    val_loader = DataLoader(RadioDataset(val_df, train_dir), batch_size=64, shuffle=False)
    
    # Load all 5 folds
    models = []
    for i in range(5):
        m = DenseHybridNet().to(device)
        path = f"fold_{i}_swa.pth"
        if os.path.exists(path):
            state_dict = torch.load(path)
            # SWA adds 'module.' prefix and 'n_averaged' key
            new_state_dict = {}
            for k, v in state_dict.items():
                if k.startswith('module.'):
                    new_state_dict[k[7:]] = v
                elif k != 'n_averaged':
                    new_state_dict[k] = v
            m.load_state_dict(new_state_dict)
            m.eval()
            models.append(m)
            print(f"Loaded Fold {i} SWA weights.")

    print(f"Starting Super-Ensemble Evaluation with 10-fold TTA on {len(models)} models...")
    
    correct = 0
    total = 0
    
    with torch.no_grad():
        for images, labels in val_loader:
            images, labels = images.to(device), labels.to(device)
            
            # Aggregate probabilities across all models and all TTA shifts
            batch_probs = []
            
            # TTA Shifts
            shifts = [0, -15, 15, -10, 10, -5, 5, -2, 2, -20] # 10-fold TTA
            
            for m in models:
                for s in shifts:
                    img_s = torch.roll(images, s, dims=2)
                    _, cls_out = m(img_s)
                    batch_probs.append(F.softmax(cls_out, dim=1))
            
            # Mean of all models and all TTA
            avg_probs = torch.stack(batch_probs).mean(0)
            preds = torch.argmax(avg_probs, dim=1)
            
            correct += (preds == labels).sum().item()
            total += labels.size(0)
            
    final_acc = correct / total
    print(f"\n==========================================")
    print(f"FINAL SUPER-ENSEMBLE ACCURACY: {final_acc*100:.2f}%")
    print(f"==========================================")

if __name__ == "__main__":
    run_super_ensemble('data/train.csv', 'data/train')
