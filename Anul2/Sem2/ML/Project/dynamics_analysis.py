import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_temporal_dynamics(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(50, replace=True).values
        temporal_vars = []
        active_bands = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            # Variance along time for each freq
            t_var = np.var(img, axis=0)
            temporal_vars.append(np.mean(t_var))
            
            # Active bands: thresholding freq projection
            freq_proj = np.max(img, axis=0)
            active_bands.append(np.sum(freq_proj > np.mean(freq_proj) + 2*np.std(freq_proj)))
            
        results[l] = {
            'mean_t_var': np.mean(temporal_vars),
            'mean_active_bands': np.mean(active_bands)
        }
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    dynamics_results = analyze_temporal_dynamics(train_df, data_dir)
    
    print("Temporal Dynamics and Sub-Band Analysis:")
    for l, v in dynamics_results.items():
        print(f"Label {l}: Temporal Var={v['mean_t_var']:.6f}, Active Bands={v['mean_active_bands']:.2f}")
