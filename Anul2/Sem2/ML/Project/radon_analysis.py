import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from skimage.transform import radon

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_radon(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    theta = np.linspace(0., 180., max(128, 55), endpoint=False)
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(20, replace=True).values
        radon_vars = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            img = (img - np.mean(img)) / (np.std(img) + 1e-6)
            sinogram = radon(img, theta=theta)
            # Variance across angles of the max projection
            # High variance = strong angular preference (lines)
            radon_vars.append(np.var(np.max(sinogram, axis=0)))
        results[l] = np.mean(radon_vars)
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    radon_results = analyze_radon(train_df, data_dir)
    
    print("Radon Angular Variance Analysis:")
    for l, v in radon_results.items():
        print(f"Label {l}: Radon Variance={v:.4f}")
