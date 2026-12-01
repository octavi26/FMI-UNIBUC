import pandas as pd
import numpy as np
from PIL import Image
import os
from scipy.stats import pearsonr
from scipy.signal import find_peaks

def extract_features(img_path):
    try:
        img = Image.open(img_path).convert('L')
    except:
        return None
    img_arr = np.array(img).astype(np.float32)
    bg = np.median(img_arr)
    img_nb = np.maximum(img_arr - bg, 0)
    
    # Feature 1: Horizontal Burst Dominance (Variance of row means)
    row_means = np.mean(img_nb, axis=1)
    h_burst = np.var(row_means)
    
    # Feature 2: Vertical CW Dominance (Variance of column means)
    col_means = np.mean(img_nb, axis=0)
    v_cw = np.var(col_means)
    
    # Feature 3: Distinct Object Count (Connected components via simple threshold)
    thresh = np.mean(img_nb) + 2*np.std(img_nb)
    binary = img_nb > thresh
    from skimage.measure import label
    obj_count = label(binary).max()
    
    # Feature 4: Total Signal Energy
    total_energy = np.sum(img_nb)
    
    return h_burst, v_cw, obj_count, total_energy

df = pd.read_csv('data/train.csv')
train_dir = 'data/train'
features = []
labels = []

for _, row in df.iterrows():
    f = extract_features(os.path.join(train_dir, row['id']))
    if f is not None:
        features.append(f)
        labels.append(row['label'] - 1)

feat_arr = np.array(features)
feat_names = ['Horizontal Burst Dominance', 'Vertical CW Dominance', 'Distinct Object Count', 'Total Signal Energy']

corrs = [pearsonr(feat_arr[:, i], labels)[0] for i in range(len(feat_names))]
print("| Feature | Pearson Correlation |")
print("| :--- | :--- |")
for name, corr in zip(feat_names, corrs):
    print(f"| {name} | {corr:.4f} |")

best_idx = np.argmax(np.abs(corrs))
print(f"\nDefinitive Driver: {feat_names[best_idx]}")
