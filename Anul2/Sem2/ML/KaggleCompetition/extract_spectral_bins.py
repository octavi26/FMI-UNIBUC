import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from skimage.color import rgb2gray
from skimage.transform import resize

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/spectral_bins.json'

def extract_spectral_bins(img_path):
    """
    Downsample the spectrogram into a grid to capture spatial energy distribution.
    16 (time) x 8 (freq) = 128 bins.
    Each bin gets: Mean energy + Variance = 256 features.
    """
    img = plt.imread(img_path)
    if img.ndim == 3:
        img = rgb2gray(img[:, :, :3])
    
    # 1. Log scale and normalize
    img_log = np.log10(img + 1e-6)
    img_norm = (img_log - img_log.min()) / (img_log.max() - img_log.min() + 1e-6)
    
    # 2. Resample to 16x8 using mean (Energy Density)
    # This acts as a spatial pooling layer
    energy_map = resize(img_norm, (16, 8), anti_aliasing=True, mode='reflect')
    
    # 3. Local Variance Map
    # To find variance, we can look at the squared diff from the mean
    # Or just resize the squared image and subtract squared mean
    sq_img = img_norm**2
    sq_map = resize(sq_img, (16, 8), anti_aliasing=True, mode='reflect')
    var_map = np.maximum(0, sq_map - energy_map**2)
    
    # Flatten both maps
    return np.concatenate([energy_map.flatten(), var_map.flatten()]).tolist()

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    print(f"Extracting 256 spectral bin features for {total} images...")
    
    for idx, row in df.iterrows():
        try:
            feats = extract_spectral_bins(os.path.join(img_dir, row['id']))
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
    print(f"Saved spectral bin features to {OUTPUT_JSON}")
