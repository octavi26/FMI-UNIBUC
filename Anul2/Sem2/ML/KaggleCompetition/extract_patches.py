import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from skimage.color import rgb2gray
from scipy.ndimage import gaussian_filter

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/patch_features.json'

def extract_patch_features(img_path):
    """
    Divide the spectrogram into local patches and extract statistics.
    This captures spatial concentration of energy.
    """
    img = plt.imread(img_path)
    if img.ndim == 3:
        img = rgb2gray(img[:, :, :3])
    
    # Preprocessing: Basic log scaling to see signals
    img_log = np.log10(img + 1e-6)
    img_norm = (img_log - img_log.min()) / (img_log.max() - img_log.min() + 1e-6)
    
    h, w = img_norm.shape
    features = []
    
    # 1. Global stats (2 features)
    features.append(float(np.mean(img_norm)))
    features.append(float(np.std(img_norm)))
    
    # 2. Patch stats (4x4 grid = 16 patches * 2 metrics = 32 features)
    rows = np.linspace(0, h, 5, dtype=int)
    cols = np.linspace(0, w, 5, dtype=int)
    
    for i in range(4):
        for j in range(4):
            patch = img_norm[rows[i]:rows[i+1], cols[j]:cols[j+1]]
            features.append(float(np.mean(patch)))
            features.append(float(np.std(patch)))
            
    # 3. Frequency Band Energy (4 bands * 2 metrics = 8 features)
    for j in range(4):
        band = img_norm[:, cols[j]:cols[j+1]]
        features.append(float(np.mean(band)))
        features.append(float(np.std(band)))
        
    return features # Total 42 dimensions

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    print(f"Extracting patch features for {total} images...")
    
    for idx, row in df.iterrows():
        try:
            feats = extract_patch_features(os.path.join(img_dir, row['id']))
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
    print(f"Saved patch features to {OUTPUT_JSON}")
