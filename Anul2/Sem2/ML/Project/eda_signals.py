import os
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter
from skimage.metrics import structural_similarity as ssim
from skimage.transform import hough_line, hough_line_peaks
from skimage.io import imread
from skimage.color import rgb2gray

def preprocess(img_path):
    img = imread(img_path)
    if len(img.shape) == 3:
        if img.shape[2] == 4:
            img = img[:, :, :3]
        img = rgb2gray(img)
    img = np.log10(img.astype(np.float32) + 1e-6)
    bg = gaussian_filter(img, sigma=5)
    img = img - bg
    img = (img - img.min()) / (img.max() - img.min() + 1e-6)
    return img

def analyze_intra_class(df, data_dir, label, n_samples=10):
    samples = df[df['label'] == label].sample(n_samples)['id'].values
    images = [preprocess(os.path.join(data_dir, s)) for s in samples]
    
    variances = []
    ssims = []
    for i in range(len(images)):
        variances.append(np.var(images[i]))
        for j in range(i + 1, len(images)):
            s = ssim(images[i], images[j], data_range=1.0)
            ssims.append(s)
            
    return np.mean(variances), np.mean(ssims), np.std(ssims)

from skimage.measure import label as label_blobs
from scipy.stats import entropy

def analyze_inter_class(df, data_dir):
    results = {}
    for label in sorted(df['label'].unique()):
        samples = df[df['label'] == label].sample(20)['id'].values
        energies = []
        hough_counts = []
        entropies = []
        blob_counts = []
        
        for s in samples:
            img = preprocess(os.path.join(data_dir, s))
            energies.append(np.sum(img))
            
            # Entropy
            hist, _ = np.histogram(img, bins=256, range=(0, 1), density=True)
            entropies.append(entropy(hist + 1e-6))
            
            # Blobs
            blobs = label_blobs(img > 0.7)
            blob_counts.append(np.max(blobs))
            
            # Hough
            tested_angles = np.linspace(-np.pi / 2, np.pi / 2, 360, endpoint=False)
            h, theta, d = hough_line(img > 0.6, theta=tested_angles)
            accums, angles, dists = hough_line_peaks(h, theta, d, min_distance=10, threshold=0.4 * h.max())
            hough_counts.append(len(accums))
            
        results[label] = {
            'mean_energy': np.mean(energies),
            'mean_hough': np.mean(hough_counts),
            'mean_entropy': np.mean(entropies),
            'mean_blobs': np.mean(blob_counts)
        }
    return results

if __name__ == '__main__':
    train_df = pd.read_csv('data/train.csv')
    data_dir = 'data/train'
    
    print('Intra-Class Analysis:')
    for label in [1, 5]: # Simplified for speed
        m_var, m_ssim, s_ssim = analyze_intra_class(train_df, data_dir, label)
        print(f'Label {label}: Var={m_var:.4f}, SSIM={m_ssim:.4f}')
        
    print('\nInter-Class Analysis:')
    inter_results = analyze_inter_class(train_df, data_dir)
    for label, res in inter_results.items():
        print(f'Label {label}: E={res["mean_energy"]:.0f}, H={res["mean_hough"]:.1f}, Ent={res["mean_entropy"]:.2f}, B={res["mean_blobs"]:.1f}')
