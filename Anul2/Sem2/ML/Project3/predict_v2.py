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
from model import HorizonNet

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

def run_v2_submission():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Prediction Platform: {device}")
    
    test_csv = 'data/test.csv'
    test_dir = 'data/test'
    output_csv = 'submission_v2.csv'
    
    if not os.path.exists(test_csv):
        print("Error: data/test.csv not found.")
        return

    df = pd.read_csv(test_csv)
    # Using larger batch size for faster prediction on GPU
    test_loader = DataLoader(TestDataset(df, test_dir), batch_size=128, shuffle=False, num_workers=4)
    
    # Load all 5 folds
    models = []
    for i in range(5):
        m = HorizonNet().to(device)
        path = f"best_fold_{i}.pth"
        if os.path.exists(path):
            m.load_state_dict(torch.load(path, map_location=device))
            m.eval()
            models.append(m)
            print(f"Loaded Fold {i}")
        else:
            print(f"Warning: {path} not found, skipping.")

    if not models:
        print("No models found! Cannot proceed with prediction.")
        return

    print(f"Processing {len(df)} images with 5-Fold Ensemble + 10-fold TTA...")
    
    all_ids = []
    all_preds = []
    # 10 Horizontal shifts for TTA (since objects are horizontal lines)
    shifts = [0, -10, 10, -5, 5, -2, 2, -15, 15, 20]
    
    start_time = time.time()
    total_samples = len(df)
    processed_samples = 0
    
    with torch.no_grad():
        for images, img_ids in test_loader:
            images = images.to(device)
            # Use float64 for higher precision averaging if needed, though float32 is standard
            batch_probs = torch.zeros((images.size(0), 4), device=device)
            
            for m in models:
                for s in shifts:
                    # Roll horizontally to capture lines at different 'time' starts
                    img_s = torch.roll(images, s, dims=3) # dims=3 because [B, C, H, W]
                    logits = m(img_s)
                    probs = torch.sigmoid(logits)
                    batch_probs += probs
            
            # Average the sigmoid probabilities
            avg_probs = batch_probs / (len(models) * len(shifts))
            
            # Convert Ordinal Sigmoids back to labels (1-5)
            # (avg_probs > 0.5).sum(dim=1) + 1
            preds = (avg_probs > 0.5).sum(dim=1) + 1
            
            all_ids.extend(img_ids)
            all_preds.extend(preds.cpu().numpy())
            
            processed_samples += len(img_ids)
            elapsed = time.time() - start_time
            if processed_samples % 128 == 0 or processed_samples == total_samples:
                eta = (elapsed / processed_samples) * (total_samples - processed_samples)
                sys.stdout.write(f"\rProgress: {processed_samples}/{total_samples} | Elapsed: {format_time(elapsed)} | ETA: {format_time(eta)}")
                sys.stdout.flush()
                
    submission_df = pd.DataFrame({'id': all_ids, 'label': all_preds})
    submission_df.to_csv(output_csv, index=False)
    print(f"\n\nSuccess! Final submission saved to: {output_csv}")

if __name__ == "__main__":
    run_v2_submission()
