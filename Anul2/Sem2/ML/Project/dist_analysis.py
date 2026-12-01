import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.stats import skew, kurtosis

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_distributions(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(50, replace=True).values
        skews = []
        kurts = []
        high_energy_pixels = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            img_flat = img.flatten()
            skews.append(skew(img_flat))
            kurts.append(kurtosis(img_flat))
            # Count pixels in top 5% of global intensity range (0-1)
            high_energy_pixels.append(np.sum(img_flat > 0.8))
            
        results[l] = {
            'mean_skew': np.mean(skews),
            'mean_kurt': np.mean(kurts),
            'mean_high_energy': np.mean(high_energy_pixels)
        }
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    dist_results = analyze_distributions(train_df, data_dir)
    
    print("Intensity Distribution Analysis:")
    for l, v in dist_results.items():
        print(f"Label {l}: Skew={v['mean_skew']:.4f}, Kurt={v['mean_kurt']:.4f}, High Energy Px (>0.8)={v['mean_high_energy']:.1f}")
