import os
import cv2
import pandas as pd
import numpy as np

def analyze_gradients():
    df = pd.read_csv('data/train.csv')
    img_dir = 'data/train'
    
    stats = {1: {'horiz': [], 'vert': []}, 2: {'horiz': [], 'vert': []},
             3: {'horiz': [], 'vert': []}, 4: {'horiz': [], 'vert': []},
             5: {'horiz': [], 'vert': []}}
             
    # Sample 500 images
    sample_df = df.sample(n=min(500, len(df)), random_state=42)
    
    for _, row in sample_df.iterrows():
        img_name = os.path.join(img_dir, row['id'])
        label = int(row['label'])
        image = cv2.imread(img_name, cv2.IMREAD_GRAYSCALE)
        
        if image is None: continue
        
        # Calculate gradients using Sobel
        grad_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3) # Vertical edges (horizontal changes)
        grad_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3) # Horizontal edges (vertical changes)
        
        abs_grad_x = cv2.convertScaleAbs(grad_x)
        abs_grad_y = cv2.convertScaleAbs(grad_y)
        
        # Mean gradient magnitudes
        stats[label]['vert'].append(np.mean(abs_grad_x)) # edges that run vertically
        stats[label]['horiz'].append(np.mean(abs_grad_y)) # edges that run horizontally
        
    print("\n--- Empirical Data Analysis: Gradient Magnitudes ---")
    print("A higher Vertical Edge score means the objects form vertical lines/streaks.")
    print("A higher Horizontal Edge score means the objects form horizontal lines.")
    for label in sorted(stats.keys()):
        v_mean = np.mean(stats[label]['vert']) if stats[label]['vert'] else 0
        h_mean = np.mean(stats[label]['horiz']) if stats[label]['horiz'] else 0
        print(f"Label {label}: Vertical Edge Score = {v_mean:.2f} | Horizontal Edge Score = {h_mean:.2f}")

if __name__ == "__main__":
    analyze_gradients()
