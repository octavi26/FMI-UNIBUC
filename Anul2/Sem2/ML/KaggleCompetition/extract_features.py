import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter, median_filter as scipy_median_filter
from scipy.signal import find_peaks
from skimage.transform import radon, probabilistic_hough_line
from skimage.morphology import skeletonize
from skimage.color import rgb2gray

# Configuration
TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/processed_features.json'

def get_processed_img(img_path):
    """Load and apply optimized preprocessing."""
    img = plt.imread(img_path)
    if img.ndim == 3:
        img = rgb2gray(img[:, :, :3])
    
    # Log scaling and background subtraction to isolate signals
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_best_features(img_path):
    """Extract the most discriminative features identified during analysis."""
    processed = get_processed_img(img_path)
    
    # 1. Hough Lines (Counting linear structures)
    thresh = np.percentile(processed, 95)
    binary = processed > thresh
    skeleton = skeletonize(binary)
    lines = probabilistic_hough_line(skeleton, threshold=5, line_length=15, line_gap=3)
    num_hough_lines = len(lines)
    
    # 2. X-Projection Peaks (Frequency domain complexity)
    x_proj = np.sum(processed, axis=0)
    peaks, _ = find_peaks(x_proj, height=np.mean(x_proj) * 1.2, distance=3)
    num_x_peaks = len(peaks)
    x_var = np.var(x_proj)
    
    # 3. Radon Complexity (Geometric distribution)
    # Using fewer angles (45) for speed during bulk extraction
    sinogram = radon(processed, theta=np.linspace(0., 180., 45, endpoint=False))
    radon_std = np.std(sinogram)
    radon_max = np.max(sinogram)
    
    # 4. Skeleton Metrics (Signal path length)
    skeleton_len = np.sum(skeleton)
    
    # Combine into a flat feature vector
    return [
        num_hough_lines, 
        num_x_peaks, 
        x_var, 
        radon_std, 
        radon_max, 
        skeleton_len
    ]

def process_dataset(csv_path, img_dir, has_labels=True):
    """Loop through CSV and extract features for all images."""
    if not os.path.exists(csv_path):
        print(f"Skipping: {csv_path} not found.")
        return None, None, None

    df = pd.read_csv(csv_path)
    # df = df.head(500) # Uncomment for quick testing
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    
    print(f"Processing {total} images from {img_dir}...")
    
    for idx, row in df.iterrows():
        img_id = row['id']
        img_path = os.path.join(img_dir, img_id)
        
        try:
            feats = extract_best_features(img_path)
            features_list.append(feats)
            ids.append(img_id)
            if has_labels:
                labels.append(int(row['label']))
        except Exception as e:
            print(f"\nError processing {img_id}: {e}")
            continue
            
        if (idx + 1) % 50 == 0 or (idx + 1) == total:
            elapsed = time.time() - start_time
            eta = (elapsed / (idx + 1)) * (total - (idx + 1))
            print(f"\rProgress: {(idx+1)/total:.1%} | ETA: {int(eta//60)}m {int(eta%60)}s", end="")
            
    print("\nExtraction complete.")
    return np.array(features_list), np.array(labels) if has_labels else None, ids

if __name__ == "__main__":
    # Process Train and Test
    X_train, Y_train, train_ids = process_dataset(TRAIN_CSV, TRAIN_DIR, has_labels=True)
    X_test, _, test_ids = process_dataset(TEST_CSV, TEST_DIR, has_labels=False)
    
    # Save to JSON for ML models
    output_data = {
        "feature_names": ["num_hough_lines", "num_x_peaks", "x_var", "radon_std", "radon_max", "skeleton_len"],
        "X_train": X_train.tolist() if X_train is not None else [],
        "Y_train": Y_train.tolist() if Y_train is not None else [],
        "train_ids": train_ids if train_ids is not None else [],
        "X_test": X_test.tolist() if X_test is not None else [],
        "test_ids": test_ids if test_ids is not None else []
    }
    
    with open(OUTPUT_JSON, 'w') as f:
        json.dump(output_data, f)
        
    print(f"Final processed dataset saved to {OUTPUT_JSON}")
    print(f"Feature Vector Shape: {X_train.shape if X_train is not None else 'N/A'}")
