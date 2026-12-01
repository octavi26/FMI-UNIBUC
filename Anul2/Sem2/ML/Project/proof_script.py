import pandas as pd
import numpy as np
from PIL import Image
import os
from scipy.signal import find_peaks

def count_peaks(img_path):
    img = np.array(Image.open(img_path).convert('L')).astype(np.float32)
    bg = np.median(img)
    img_nb = np.maximum(img - bg, 0)
    
    thresh = np.percentile(img_nb, 95)
    mask = img_nb > thresh
    
    col_prof = np.max(mask, axis=0)
    v_peaks, _ = find_peaks(col_prof.astype(float), distance=3)
    
    row_prof = np.max(mask, axis=1)
    h_peaks, _ = find_peaks(row_prof.astype(float), distance=3)
    
    return len(h_peaks), len(v_peaks)

df = pd.read_csv('data/train.csv')
samples = pd.concat([df[df['label'] == l].sample(5, random_state=42) for l in [2, 3, 4, 5]])
results = []

for _, row in samples.iterrows():
    h, v = count_peaks(os.path.join('data/train', row['id']))
    results.append([row['id'], row['label'], h, v])

print("| Image ID | True Label | Detected Horizontal Peaks | Detected Vertical Peaks |")
print("| :--- | :--- | :--- | :--- |")
for r in results:
    print(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
