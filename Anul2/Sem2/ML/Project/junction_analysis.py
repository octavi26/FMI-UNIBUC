import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from skimage.morphology import skeletonize
from scipy.ndimage import convolve

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_junctions(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    # 3x3 kernel to count neighbors
    kernel = np.array([[1, 1, 1],
                       [1, 0, 1],
                       [1, 1, 1]])
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(20, replace=True).values
        junction_counts = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            # Thresholding to get binary mask
            mask = img > np.mean(img) + 3*np.std(img)
            if np.sum(mask) == 0:
                junction_counts.append(0)
                continue
            skel = skeletonize(mask)
            # Count neighbors for each pixel in skeleton
            neighbors = convolve(skel.astype(int), kernel, mode='constant') * skel
            junctions = np.sum(neighbors > 2)
            junction_counts.append(junctions)
            
        results[l] = np.mean(junction_counts)
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    junction_results = analyze_junctions(train_df, data_dir)
    
    print("Topological Junction Analysis (Skeleton Intersection Points):")
    for l, v in junction_results.items():
        print(f"Label {l}: Mean Junctions={v:.2f}")
