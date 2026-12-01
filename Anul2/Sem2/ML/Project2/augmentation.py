import os
import numpy as np
import pandas as pd
from PIL import Image
import time
import sys

def synthesize_rf_data(train_dir, csv_path, output_dir, n_samples=2000):
    df = pd.read_csv(csv_path)
    c1 = df[df['label'] == 1]['id'].tolist()
    c0 = df[df['label'] == 0]['id'].tolist()
    os.makedirs(output_dir, exist_ok=True)
    tpls = []
    
    print("Extracting templates...")
    for i, f in enumerate(c1[:1000]):
        try:
            img = np.array(Image.open(os.path.join(train_dir, f)).convert('L')) / 255.0
            y = np.argmax(np.var(img, axis=1))
            t = img[max(0, y-2):min(128, y+3), :]
            if t.shape[0] == 5: tpls.append(t)
        except: continue
        if i % 100 == 0:
            print(f"Extraction: {i/1000*100:.1f}% done")

    res = []
    start_time = time.time()
    print(f"Synthesizing {n_samples} images...")
    for i in range(n_samples):
        n = np.random.randint(1, 5)
        if c0:
            bg = np.array(Image.open(os.path.join(train_dir, np.random.choice(c0))).convert('L')) / 255.0
        else:
            bg = np.random.normal(0.05, 0.01, (128, 55))
        for _ in range(n):
            t = tpls[np.random.randint(len(tpls))]
            y = np.random.randint(0, 123)
            bg[y:y+5, :] = np.maximum(bg[y:y+5, :], t)
        fn = f"syn_{i}.png"
        Image.fromarray((bg * 255).astype(np.uint8)).save(os.path.join(output_dir, fn))
        res.append({'id': fn, 'label': n})
        
        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            done = (i + 1) / n_samples
            eta = (elapsed / done) - elapsed
            print(f"Synthesis: {done*100:.1f}% | ETA: {eta:.1f}s")
            
    pd.DataFrame(res).to_csv(os.path.join(output_dir, "synthetic.csv"), index=False)

if __name__ == "__main__":
    synthesize_rf_data("data/train", "data/train.csv", "data/synthetic")
