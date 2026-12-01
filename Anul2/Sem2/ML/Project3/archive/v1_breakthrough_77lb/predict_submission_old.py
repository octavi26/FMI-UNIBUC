import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import cv2
import os
import sys
import time

# Add breakthrough directory to path to import the model
sys.path.append(os.path.join(os.getcwd(), 'breakthrough_89acc'))
from model import DenseHybridNet

class TestDataset(Dataset):
    def __init__(self, df, img_dir):
        self.df = df
        self.img_dir = img_dir
    def __len__(self): return len(self.df)
    def __getitem__(self, idx):
        img_id = self.df.iloc[idx, 0]
        img_name = os.path.join(self.img_dir, img_id)
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        if image is None: 
            image = np.zeros((128, 55), dtype=np.uint8)
        image = image.astype(np.float32) / 255.0
        return torch.from_numpy(np.expand_dims(image, 0)), img_id

def format_time(seconds):
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"

def run_submission():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Executing on: {device}")
    
    test_csv = 'data/test.csv'
    test_dir = 'data/test'
    output_csv = 'submission.csv'
    
    df = pd.read_csv(test_csv)
    test_loader = DataLoader(TestDataset(df, test_dir), batch_size=64, shuffle=False, num_workers=4)
    
    # Load all 5 folds
    models = []
    weight_dir = 'breakthrough_89acc'
    for i in range(5):
        m = DenseHybridNet().to(device)
        path = os.path.join(weight_dir, f"fold_{i}_swa.pth")
        if os.path.exists(path):
            state_dict = torch.load(path, map_location=device)
            new_state_dict = {}
            for k, v in state_dict.items():
                if k.startswith('module.'):
                    new_state_dict[k[7:]] = v
                elif k != 'n_averaged':
                    new_state_dict[k] = v
            m.load_state_dict(new_state_dict)
            m.eval()
            models.append(m)
            print(f"Initialized Fold {i}")

    if not models:
        print("No models found!")
        return

    print(f"Processing {len(df)} images with 10-fold TTA ensemble...")
    
    all_ids = []
    all_preds = []
    shifts = [0, -15, 15, -10, 10, -5, 5, -2, 2, -20]
    
    start_time = time.time()
    total_samples = len(df)
    processed_samples = 0
    
    with torch.no_grad():
        for images, img_ids in test_loader:
            images = images.to(device)
            total_probs = None
            
            for m in models:
                for s in shifts:
                    img_s = torch.roll(images, s, dims=2)
                    _, cls_out = m(img_s)
                    probs = F.softmax(cls_out, dim=1)
                    if total_probs is None:
                        total_probs = probs
                    else:
                        total_probs += probs
            
            preds = torch.argmax(total_probs, dim=1) + 1
            all_ids.extend(img_ids)
            all_preds.extend(preds.cpu().numpy())
            
            processed_samples += len(img_ids)
            elapsed = time.time() - start_time
            percentage = (processed_samples / total_samples) * 100
            
            if processed_samples > 0:
                eta_seconds = (elapsed / processed_samples) * (total_samples - processed_samples)
                eta_str = format_time(eta_seconds)
                sys.stdout.write(f"\rProgress: {processed_samples}/{total_samples} [{percentage:6.2f}%] | Elapsed: {format_time(elapsed)} | ETA: {eta_str}")
                sys.stdout.flush()
                
    submission_df = pd.DataFrame({'id': all_ids, 'label': all_preds})
    submission_df.to_csv(output_csv, index=False)
    print(f"\n\nDone! Submission saved to: {output_csv}")

if __name__ == "__main__":
    run_submission()
