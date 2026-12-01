import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
from skimage.color import rgb2gray
from skimage.transform import hough_line, hough_line_peaks

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/physical_features.json'

def get_processed_img(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3: img = rgb2gray(img[:, :, :3])
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_physical_signal_features(img_path):
    processed = get_processed_img(img_path)
    
    # 1. Bandwidth & Spacing (X-Projection)
    x_proj = np.sum(processed, axis=0)
    # distance=2 is about 2 pixels, height is slightly above mean
    peaks, properties = find_peaks(x_proj, height=np.mean(x_proj)*1.1, distance=2, width=1)
    
    num_peaks = len(peaks)
    avg_bandwidth = np.mean(properties['widths']) if len(peaks) > 0 else 0
    
    if len(peaks) > 1:
        spacing_regularity = np.std(np.diff(peaks))
    else:
        spacing_regularity = 0
        
    # 2. Temporal Continuity (Y-Projection)
    y_proj = np.sum(processed, axis=1)
    temporal_variance = np.var(y_proj) 
    
    # 3. Peak-to-Average Power Ratio (PAPR)
    papr = np.max(processed) / (np.mean(processed) + 1e-6)
    
    # 4. Angular Dominance (Hough)
    # Using simple hough because we want global angle distribution
    h, theta, d = hough_line(processed > 0.5)
    accum, vals, dists = hough_line_peaks(h, theta, d, num_peaks=3)
    dominant_angle_std = np.std(vals) if len(vals) > 0 else 0

    return [
        float(num_peaks),           # 1. Count
        float(avg_bandwidth),       # 2. Signal thickness
        float(spacing_regularity),  # 3. Frequency organization
        float(temporal_variance),   # 4. Pulse vs Continuous
        float(papr),                # 5. Signal clarity
        float(dominant_angle_std)   # 6. Angle consistency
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
            feats = extract_physical_signal_features(os.path.join(img_dir, row['id']))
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
    print("Starting Physical Feature Extraction...")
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
    print(f"Saved physical features to {OUTPUT_JSON}")
