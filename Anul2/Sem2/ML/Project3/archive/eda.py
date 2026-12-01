import pandas as pd
import numpy as np
import cv2
import os
from scipy.stats import entropy
import matplotlib.pyplot as plt

def calculate_shannon_entropy(image):
    # Calculate histogram
    hist = cv2.calcHist([image], [0], None, [256], [0, 256])
    hist = hist.flatten() / hist.sum()
    # Calculate entropy
    return entropy(hist, base=2)

def analyze_data(train_csv, train_dir):
    df = pd.read_csv(train_csv)
    print(f"Total training samples: {len(df)}")
    
    unique_labels = sorted(df['label'].unique())
    report = []
    
    for label in unique_labels:
        samples = df[df['label'] == label].head(10)
        entropies = []
        row_stds = []
        col_stds = []
        peaks_list = []
        
        for idx, row in samples.iterrows():
            img_path = os.path.join(train_dir, row['id'])
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is None: continue
            
            # Shannon Entropy
            ent = calculate_shannon_entropy(img)
            entropies.append(ent)
            
            # Row and Column statistics
            row_stds.append(np.std(np.sum(img, axis=1)))
            col_stds.append(np.std(np.sum(img, axis=0)))
            
            # Simple peak counting (naive)
            # Threshold and find contours
            _, thresh = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            peaks_list.append(len(contours))
            
        report.append({
            'label': label,
            'avg_entropy': np.mean(entropies),
            'avg_row_std': np.mean(row_stds),
            'avg_col_std': np.mean(col_stds),
            'avg_peaks': np.mean(peaks_list)
        })
        
    report_df = pd.DataFrame(report)
    print("\nFeature Analysis per Label:")
    print(report_df)
    
    # Save a small sample for visual inspection (concepts only, as I can't see the images)
    # But I can check image dimensions
    sample_img_path = os.path.join(train_dir, df.iloc[0]['id'])
    sample_img = cv2.imread(sample_img_path, cv2.IMREAD_GRAYSCALE)
    if sample_img is not None:
        print(f"\nSample image dimensions: {sample_img.shape}")

if __name__ == "__main__":
    analyze_data('data/train.csv', 'data/train')
