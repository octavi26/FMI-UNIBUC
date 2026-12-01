import os
import json
import time
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from skimage.color import rgb2gray
from skimage.filters import gaussian

TRAIN_CSV = 'data/train.csv'
TEST_CSV = 'data/test.csv'
TRAIN_DIR = 'data/train'
TEST_DIR = 'data/test'
OUTPUT_JSON = 'data/data.json'

def extract_features(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3:
        img = rgb2gray(img[:, :, :3])

    # Apply blur to get rid of noise
    img = gaussian(img, sigma=1.0)
    
    # Apply threshold to isolate signals
    thresh = np.mean(img) + np.std(img)
    binary = (img > thresh).astype(np.float32)
    
    # Add vertically and horizontally
    v_sum = np.sum(binary, axis=0)
    h_sum = np.sum(binary, axis=1)

    return np.concatenate([v_sum, h_sum]).tolist()

def process_dataset(csv_path, img_dir, has_labels=True):
    if not os.path.exists(csv_path): return None, None, None
    df = pd.read_csv(csv_path)
    
    features_list = []
    labels = []
    ids = []
    
    total = len(df)
    start_time = time.time()
    print(f"Extracting features from {total} images...")
    
    for idx, row in df.iterrows():
        try:
            feats = extract_features(os.path.join(img_dir, row['id']))
            features_list.append(feats)
            ids.append(row['id'])
            if has_labels: labels.append(int(row['label']))
        except: continue
            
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
    print(f"Saved feature vectors to {OUTPUT_JSON}")
