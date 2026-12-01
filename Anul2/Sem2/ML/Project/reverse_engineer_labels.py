import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.ndimage import gaussian_filter
from skimage.measure import label as label_blobs
from skimage.measure import regionprops

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_intensities(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(50, replace=True).values
        max_intensities = []
        mean_intensities = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            max_intensities.append(np.max(img))
            mean_intensities.append(np.mean(img))
        results[l] = {
            'max_mean': np.mean(max_intensities),
            'max_std': np.std(max_intensities),
            'mean_mean': np.mean(mean_intensities)
        }
    return results

def analyze_continuity(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(20, replace=True).values
        continuity_ratios = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            img_norm = (img - np.min(img)) / (np.max(img) - np.min(img) + 1e-6)
            proj = np.max(img_norm, axis=1)
            active_time = np.sum(proj > 0.5)
            continuity_ratios.append(active_time / img.shape[0])
        results[l] = np.mean(continuity_ratios)
    return results

def analyze_spatial(df, data_dir):
    # Analyzing Label 5 for overlaps
    ids = df[df['label'] == 5]['id'].sample(20, replace=True).values
    min_dist = []
    for img_id in ids:
        img = load_img(data_dir, img_id)
        img_norm = (img - np.min(img)) / (np.max(img) - np.min(img) + 1e-6)
        blobs = label_blobs(img_norm > 0.7)
        props = regionprops(blobs)
        centers = [p.centroid[1] for p in props if p.area > 5]
        if len(centers) > 1:
            centers.sort()
            min_dist.append(np.min(np.diff(centers)))
    return np.mean(min_dist) if min_dist else 0

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    intensities = analyze_intensities(train_df, data_dir)
    continuity = analyze_continuity(train_df, data_dir)
    spatial_dist = analyze_spatial(train_df, data_dir)
    
    print("Intensity Analysis:")
    for l, v in intensities.items():
        print(f"Label {l}: Max={v['max_mean']:.4f} (std={v['max_std']:.4f}), Mean={v['mean_mean']:.4f}")
    
    print("\nContinuity Analysis:")
    for l, v in continuity.items():
        print(f"Label {l}: Continuity Ratio={v:.4f}")
        
    print(f"\nMinimum Spatial Separation (Label 5): {spatial_dist:.2f} pixels")
