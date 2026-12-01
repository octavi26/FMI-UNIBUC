import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
from model import DenseHybridNet

class TestDataset(Dataset):
    def __init__(self, df, img_dir):
        self.df = df
        self.img_dir = img_dir
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        img_name = os.path.join(self.img_dir, self.df.iloc[idx, 0])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        if image is None: 
            print(f"Warning: Could not read {img_name}")
            image = np.zeros((128, 55), dtype=np.uint8)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), self.df.iloc[idx, 0]

def run_prediction(test_csv, test_dir, output_csv):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    df = pd.read_csv(test_csv)
    test_loader = DataLoader(TestDataset(df, test_dir), batch_size=64, shuffle=False)
    
    # Load all 5 folds
    models = []
    for i in range(5):
        m = DenseHybridNet().to(device)
        path = f"fold_{i}_swa.pth"
        if os.path.exists(path):
            state_dict = torch.load(path, map_location=device)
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
        else:
            print(f"Warning: Fold {i} weights not found at {path}")

    if not models:
        print("No models loaded! Exiting.")
        return

    print(f"Starting Prediction with 10-fold TTA on {len(models)} models...")
    
    results = []
    
    with torch.no_grad():
        for images, img_ids in test_loader:
            images = images.to(device)
            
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
            preds = torch.argmax(avg_probs, dim=1) + 1 # +1 because classes are 1-5
            
            for img_id, pred in zip(img_ids, preds):
                results.append({'id': img_id, 'label': pred.item()})
                
    submission_df = pd.DataFrame(results)
    submission_df.to_csv(output_csv, index=False)
    print(f"Saved predictions to {output_csv}")

if __name__ == "__main__":
    # Adjust paths relative to breakthrough_89acc/
    run_prediction('../data/test.csv', '../data/test', '../submission.csv')
