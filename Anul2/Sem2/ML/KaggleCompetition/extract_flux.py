import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter
from skimage.color import rgb2gray

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/flux_features.json'

def get_processed_img(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3: img = rgb2gray(img[:, :, :3])
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_spectral_flux(img_path):
    """
    Measures how much the signal changes from one time step (row) to the next.
    Physical meaning: High flux = many changing/intermittent signals.
    """
    processed = get_processed_img(img_path) # Shape (128, 55)
    
    # Calculate difference between consecutive rows (Time steps)
    flux_diff = np.diff(processed, axis=0) # Shape (127, 55)
    
    # Only consider positive changes (energy increases)
    flux_pos = np.maximum(0, flux_diff)
    
    # Calculate stats over the flux
    mean_flux = np.mean(flux_pos)
    std_flux = np.std(flux_pos)
    max_flux = np.max(flux_pos)
    
    # Flux over frequency (X-axis) - how much the frequency profile 'jitters'
    freq_flux = np.mean(np.diff(processed, axis=1)**2)

    return [
        float(mean_flux),
        float(std_flux),
        float(max_flux),
        float(freq_flux)
    ]

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    
    for idx, row in df.iterrows():
        try:
            feats = extract_spectral_flux(os.path.join(img_dir, row['id']))
            features_list.append(feats)
            ids.append(row['id'])
            if has_labels: labels.append(int(row['label']))
        except: continue
            
        if (idx + 1) % 100 == 0 or (idx + 1) == total:
            elapsed = time.time() - start_time
            eta = (elapsed / (idx + 1)) * (total - (idx + 1))
            print(f"\rProgress: {(idx+1)/total:.1%} | ETA: {int(eta//60)}m {int(eta%60)}s", end="")
            
    print("\nExtraction complete.")
    return features_list, labels, ids

if __name__ == "__main__":
    print("Starting Spectral Flux Extraction...")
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
    print(f"Saved flux features to {OUTPUT_JSON}")
