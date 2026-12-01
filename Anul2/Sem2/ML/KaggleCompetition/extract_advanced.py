import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter, label
from skimage.color import rgb2gray
from skimage.measure import shannon_entropy

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/advanced_physical_features.json'

def get_processed_img(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3: img = rgb2gray(img[:, :, :3])
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_advanced_physical(img_path):
    """
    Features based on Information Theory and Morphology:
    1. Shannon Entropy: Measures the amount of 'information' or disorder in the signal.
    2. Connected Components: A direct 'blob count' after noise removal.
    3. Peak Ratio: How much the signal stands out from its immediate neighbors.
    """
    processed = get_processed_img(img_path)
    
    # 1. Shannon Entropy (Information Theory)
    # Physical meaning: More objects = more complex 'information' structure.
    entropy = shannon_entropy(processed)
    
    # 2. Connected Components (Morphology)
    # We use a strict threshold to isolate the most certain signal parts
    thresh = np.percentile(processed, 94)
    binary = processed > thresh
    labeled_array, num_features = label(binary) # num_features is the 'blob count'
    
    # 3. Local Maxima Concentration
    # If peaks are clustered, it might mean one object with many harmonics.
    x_proj = np.sum(processed, axis=0)
    top_peaks = np.sort(x_proj)[-10:] # Take top 10 energy levels
    peak_concentration = np.std(top_peaks) / (np.mean(top_peaks) + 1e-6)

    return [
        float(entropy),
        float(num_features),
        float(peak_concentration)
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
            feats = extract_advanced_physical(os.path.join(img_dir, row['id']))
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
    print("Starting Advanced Physical Feature Extraction...")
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
    print(f"Saved advanced physical features to {OUTPUT_JSON}")
