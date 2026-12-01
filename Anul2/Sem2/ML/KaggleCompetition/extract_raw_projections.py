import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from skimage.color import rgb2gray

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/raw_projections.json'

def extract_raw_projections(img_path):
    """
    Extract raw X and Y projections without aggressive cleaning.
    This preserves faint signals and original noise characteristics.
    """
    img = plt.imread(img_path)
    if img.ndim == 3:
        # Convert to grayscale but keep it raw
        img = rgb2gray(img[:, :, :3])
    
    # Simple log scaling to handle dynamic range, but NO background subtraction
    img_log = np.log10(img + 1e-6)
    
    # Normalize to [0, 1] globally for the image
    img_norm = (img_log - img_log.min()) / (img_log.max() - img_log.min() + 1e-6)
    
    # 1. Frequency Profile (X-axis)
    x_proj = np.mean(img_norm, axis=0) # 55 values
    
    # 2. Time Profile (Y-axis)
    y_proj = np.mean(img_norm, axis=1) # 128 values
    
    # Combine into a 183-dimensional vector
    return np.concatenate([x_proj, y_proj]).tolist()

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    print(f"Extracting raw projections for {total} images...")
    
    for idx, row in df.iterrows():
        try:
            feats = extract_raw_projections(os.path.join(img_dir, row['id']))
            features_list.append(feats)
            ids.append(row['id'])
            if has_labels: labels.append(int(row['label']))
        except: continue
            
        if (idx + 1) % 500 == 0 or (idx + 1) == total:
            elapsed = time.time() - start_time
            eta = (elapsed / (idx + 1)) * (total - (idx + 1))
            print(f"\rProgress: {(idx+1)/total:.1%} | ETA: {int(eta//60)}m {int(eta%60)}s", end="")
            
    print("\nExtraction complete.")
    return features_list, labels, ids

if __name__ == "__main__":
    X_train, Y_train, train_ids = process_dataset(TRAIN_CSV, TRAIN_DIR, has_labels=True)
    X_test, _, test_ids = process_dataset(TEST_CSV, TEST_DIR, has_labels=False)
    
    data = {
        "X_train": X_train,
        "Y_train": Y_train,
        "X_test": X_test,
        "test_ids": test_ids
    }
    
    with open(OUTPUT_JSON, 'w') as f:
        json.dump(data, f)
    print(f"Saved raw projections to {OUTPUT_JSON}")
