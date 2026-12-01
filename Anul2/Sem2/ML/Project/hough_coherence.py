import os
import numpy as np
import pandas as pd
from skimage.io import imread
from skimage.color import rgb2gray
from skimage.transform import hough_line, hough_line_peaks

def load_img(data_dir, img_id):
    img = imread(os.path.join(data_dir, img_id))
    if len(img.shape) == 3:
        if img.shape[2] == 4: img = img[:, :, :3]
        img = rgb2gray(img)
    return img

def analyze_hough_coherence(df, data_dir):
    labels = sorted(df['label'].unique())
    results = {}
    for l in labels:
        ids = df[df['label'] == l]['id'].sample(20, replace=True).values
        coherence_scores = []
        for img_id in ids:
            img = load_img(data_dir, img_id)
            img = (img - np.mean(img)) / (np.std(img) + 1e-6)
            h, theta, d = hough_line(img > 0.5)
            # Take top 10 peaks and sum their accumulator values
            accums, _, _ = hough_line_peaks(h, theta, d, num_peaks=10)
            coherence_scores.append(np.sum(accums))
            
        results[l] = np.mean(coherence_scores)
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    hough_results = analyze_hough_coherence(train_df, data_dir)
    
    print("Hough Space Coherence Analysis (Sum of Top 10 Peaks):")
    for l, v in hough_results.items():
        print(f"Label {l}: Coherence={v:.2f}")
