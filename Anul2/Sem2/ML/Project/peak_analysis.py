import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.signal import find_peaks
from skimage.measure import label as label_blobs

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_peaks(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(50, replace=True).values
        peak_counts = []
        blob_counts = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            # Frequency projection
            freq_proj = np.max(img, axis=0)
            peaks, _ = find_peaks(freq_proj, height=np.mean(freq_proj)*1.5, distance=2)
            peak_counts.append(len(peaks))
            
            # Blobs
            blobs = label_blobs(img > np.mean(img) + 2*np.std(img))
            blob_counts.append(np.max(blobs))
            
        results[l] = {
            'mean_peaks': np.mean(peak_counts),
            'std_peaks': np.std(peak_counts),
            'mean_blobs': np.mean(blob_counts)
        }
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    peak_results = analyze_peaks(train_df, data_dir)
    
    print("Peak and Blob Analysis:")
    for l, v in peak_results.items():
        print(f"Label {l}: Peaks={v['mean_peaks']:.2f} (std={v['std_peaks']:.2f}), Blobs={v['mean_blobs']:.2f}")
