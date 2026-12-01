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

def analyze_density(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(50, replace=True).values
        densities = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            mean = np.mean(img)
            std = np.std(img)
            # Threshold at Mean + 4*Std
            active_px = np.sum(img > mean + 4*std)
            densities.append(active_px)
            
        results[l] = np.mean(densities)
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    density_results = analyze_density(train_df, data_dir)
    
    print("Signal Density Analysis (Pixels > Mean + 4*Std):")
    for l, v in density_results.items():
        print(f"Label {l}: Mean Active Px={v:.1f}")
