import os
import time
import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter, convolve
from scipy.signal import find_peaks
from skimage.transform import radon, probabilistic_hough_line
from skimage.morphology import skeletonize
from skimage.color import rgb2gray
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from xgboost import XGBClassifier

# --- Feature Extraction Section ---

def get_processed_img(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3: img = rgb2gray(img[:, :, :3])
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_comprehensive_features(img_path):
    processed = get_processed_img(img_path)
    
    # 1. Projections (Spectral Energy)
    x_proj = np.sum(processed, axis=0)
    y_proj = np.sum(processed, axis=1)
    
    # 2. Peak Counting (Discrete Objects)
    x_peaks, _ = find_peaks(x_proj, height=np.mean(x_proj) * 1.1, distance=2)
    y_peaks, _ = find_peaks(y_proj, height=np.mean(y_proj) * 1.1, distance=2)
    
    # 3. Geometric (Lines)
    binary = processed > np.percentile(processed, 90)
    skeleton = skeletonize(binary)
    lines = probabilistic_hough_line(skeleton, threshold=5, line_length=15, line_gap=3)
    
    # 4. Radon Transform (Angular Distribution)
    sinogram = radon(processed, theta=np.linspace(0., 180., 45, endpoint=False))
    
    # Compile Feature Vector (20 features)
    feats = [
        len(lines),                 # Hough count
        len(x_peaks),               # X-peaks count
        len(y_peaks),               # Y-peaks count
        np.mean(x_proj),            # Mean intensity X
        np.std(x_proj),             # Intensity spread X
        np.max(x_proj),             # Max peak intensity X
        np.mean(y_proj),            # Mean intensity Y
        np.std(y_proj),             # Intensity spread Y
        np.max(y_proj),             # Max peak intensity Y
        np.sum(skeleton),           # Total skeleton length
        np.std(sinogram),           # Radon variance (angular complexity)
        np.max(sinogram),           # Radon peak (strongest line)
        np.mean(sinogram),          # Radon average
        np.percentile(processed, 95), # 95th percentile intensity
        np.sum(processed > 0.5),    # Area of high-intensity pixels
    ]
    
    # Add some histogram-like features for the X-projection
    feats.extend(np.histogram(x_proj, bins=5)[0].tolist()) # 5 features
    
    return feats

# --- Training & Evaluation Section ---

def run_advanced_solution(sample_size=2000):
    df = pd.read_csv('data/train.csv')
    if sample_size > 0:
        df = df.sample(sample_size, random_state=42)
    
    X = []
    Y = []
    print(f"Extracting advanced features for {len(df)} samples...")
    start = time.time()
    for i, (idx, row) in enumerate(df.iterrows()):
        try:
            feats = extract_comprehensive_features(os.path.join('data/train', row['id']))
            X.append(feats)
            Y.append(int(row['label']))
        except: continue
        if (i+1) % 100 == 0:
            print(f"Progress: {(i+1)/len(df):.1%} | ETA: {int((time.time()-start)/(i+1)*(len(df)-(i+1)))}s", end="\r")

    X = np.array(X)
    Y = np.array(Y) - 1 # XGBoost expects 0-indexed classes (0,1,2,3,4)
    
    X_train, X_val, Y_train, Y_val = train_test_split(X, Y, test_size=0.2, random_state=42)
    
    print("\nTraining XGBoost...")
    model = XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=6, random_state=42)
    model.fit(X_train, Y_train)
    
    preds = model.predict(X_val)
    acc = accuracy_score(Y_val, preds)
    
    print(f"\n=====================================")
    print(f"Advanced XGBoost Accuracy: {acc * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val, preds))

if __name__ == "__main__":
    run_advanced_solution(sample_size=3000) # Start with a subset to verify
