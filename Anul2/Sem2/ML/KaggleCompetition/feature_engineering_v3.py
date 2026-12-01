import os
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
from skimage.color import rgb2gray
from skimage.transform import hough_line, hough_line_peaks

def get_processed_img(img_path):
    img = plt.imread(img_path)
    if img.ndim == 3: img = rgb2gray(img[:, :, :3])
    img_log = np.log10(img + 1e-6)
    img_sub = img_log - gaussian_filter(img_log, sigma=3)
    img_norm = (img_sub - img_sub.min()) / (img_sub.max() - img_sub.min() + 1e-6)
    return img_norm

def extract_physical_signal_features(img_path):
    """
    Features based on the physics of radio signals:
    1. Bandwidth: How 'thick' or 'spread' are the signals in frequency?
    2. Harmonic Spacing: Are the signals regularly spaced (like a transmitter)?
    3. Signal Continuity: Do the signals last for the whole time window?
    4. Peak SNR: How much does the signal tower over the local noise?
    """
    processed = get_processed_img(img_path)
    
    # 1. Bandwidth & Spacing (X-Projection)
    x_proj = np.sum(processed, axis=0)
    peaks, properties = find_peaks(x_proj, height=np.mean(x_proj)*1.1, distance=2, width=1)
    
    num_peaks = len(peaks)
    avg_bandwidth = np.mean(properties['widths']) if len(peaks) > 0 else 0
    
    # Harmonic Spacing (Distance between frequencies)
    if len(peaks) > 1:
        spacings = np.diff(peaks)
        spacing_regularity = np.std(spacings) # Low std means perfectly spaced signals
    else:
        spacing_regularity = 0
        
    # 2. Temporal Continuity (Y-Projection)
    # A continuous signal has a flat Y-projection. A pulsed signal is jagged.
    y_proj = np.sum(processed, axis=1)
    temporal_variance = np.var(y_proj) 
    
    # 3. Peak-to-Average Power Ratio (PAPR)
    # Common in radio to measure signal 'strength' vs background
    papr = np.max(processed) / (np.mean(processed) + 1e-6)
    
    # 4. Angular Dominance (Hough)
    # Are signals perfectly vertical (0 degrees) or slanted?
    h, theta, d = hough_line(processed > 0.5)
    accum, vals, dists = hough_line_peaks(h, theta, d, num_peaks=3)
    dominant_angle_std = np.std(vals) if len(vals) > 0 else 0

    return [
        float(num_peaks),           # Count
        float(avg_bandwidth),       # Signal thickness
        float(spacing_regularity),  # How 'organized' the frequencies are
        float(temporal_variance),    # Pulse vs Continuous
        float(papr),                # Signal clarity
        float(dominant_angle_std)   # Angle consistency
    ]

if __name__ == "__main__":
    # Test on one image
    sample_path = 'data/train/ae36b992-7c8d-42c6-851f-51aca56285ec.png'
    feats = extract_physical_signal_features(sample_path)
    print("Physical Features for sample:", feats)
