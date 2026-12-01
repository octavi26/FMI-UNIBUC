import os
import json
import time
import pandas as pd
import numpy as np
from skimage.io import imread
from skimage.color import rgb2gray
from scipy.ndimage import gaussian_filter

def process_data(csv_path, img_dir, output_json):
    df = pd.read_csv(csv_path)
    data = []
    total = len(df)
    start_time = time.time()
    
    for i, (_, row) in enumerate(df.iterrows()):
        img_path = os.path.join(img_dir, row['id'])
        img = imread(img_path)
        if len(img.shape) == 3:
            if img.shape[2] == 4: img = img[:, :, :3]
            img = rgb2gray(img)
            
        # DSP Pipeline
        img = np.log10(img.astype(np.float32) + 1.0)
        bg = gaussian_filter(img, sigma=5)
        img = img - bg
        img = (img - np.mean(img)) / (np.std(img) + 1e-6)
        
        features = img.flatten().tolist()
        data.append({
            'id': row['id'],
            'label': int(row['label']),
            'features': features
        })
        
        if (i + 1) % 100 == 0 or (i + 1) == total:
            elapsed = time.time() - start_time
            percent = ((i + 1) / total) * 100
            eta = (elapsed / (i + 1)) * (total - (i + 1))
            print(f"\rProcessing: {percent:6.2f}% | ETA: {eta:6.2f}s", end="")
    
    print("\nSaving processed data...")
    with open(output_json, 'w') as f:
        json.dump(data, f)

if __name__ == '__main__':
    process_data('data/train.csv', 'data/train', 'processed_train.json')
