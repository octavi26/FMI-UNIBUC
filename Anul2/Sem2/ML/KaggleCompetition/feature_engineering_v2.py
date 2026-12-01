import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
from skimage.transform import radon, probabilistic_hough_line
from skimage.morphology import skeletonize
from skimage.color import rgb2gray

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/data.json' # Overwriting the main data file for solution_v2

def get_processed_img(img_path):
    """Clean the signal from background noise."""
    img = plt.imread(img_path)
    if img.ndim == 3:
        img = rgb2gray(img[:, :, :3])
    
    # 1. Log Scaling: Makes faint radio signals visible
    img_log = np.log10(img + 1e-6)
    
    # 2. Background Subtraction: Removes the 'noise floor'
    bg = gaussian_filter(img_log, sigma=3)
    img_sub = img_log - bg
    
    # 3. Normalization: Scales pixels to [0, 1] for stable SVM training
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_explainable_features(img_path):
    """
    Features that represent physical properties of the radio signal:
    1. Count: How many distinct lines/peaks are there?
    2. Energy: How strong/wide is the signal?
    3. Complexity: Is the signal spread across many angles?
    """
    processed = get_processed_img(img_path)
    
    # --- 1. Count Features (Hough & Peaks) ---
    # High threshold to find only the 'core' of the signal
    binary = processed > np.percentile(processed, 92)
    skeleton = skeletonize(binary)
    lines = probabilistic_hough_line(skeleton, threshold=5, line_length=15, line_gap=3)
    
    x_proj = np.sum(processed, axis=0)
    peaks, _ = find_peaks(x_proj, height=np.mean(x_proj) * 1.15, distance=3)
    
    # --- 2. Intensity/Energy Features ---
    mean_intensity = np.mean(processed)
    max_intensity = np.max(processed)
    energy_variance = np.var(processed) # Related to 'Contrast' in GLCM
    
    # --- 3. Geometric Complexity (Radon) ---
    # Captures if lines are parallel or crossing
    sinogram = radon(processed, theta=np.linspace(0., 180., 45, endpoint=False))
    radon_std = np.std(sinogram)
    
    # Combine into a 7-dimensional explainable vector
    return [
        float(len(lines)),        # Count of detected lines
        float(len(peaks)),        # Count of frequency peaks
        float(mean_intensity),    # Overall signal presence
        float(max_intensity),     # Strongest signal part
        float(energy_variance),   # Textural contrast
        float(radon_std),         # Geometric spread
        float(np.sum(skeleton))   # Total path length
    ]

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    print(f"Extracting features for {total} images...")
    
    for idx, row in df.iterrows():
        try:
            feats = extract_explainable_features(os.path.join(img_dir, row['id']))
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
    print(f"Updated {OUTPUT_JSON} with new features.")
