# Kaggle Competition: Radio Signal Object Counting Assessment

## 1. Project Overview
The task is to count objects in noisy radio signals (spectrograms). Labels range from 1 to 5 objects. The signals are characterized by intermittent pulses, frequency-stable lines, and varying noise levels.

## 2. Feature Engineering: What We Collected
We have developed a hierarchical feature extraction pipeline, moving from simple global statistics to complex spatial and physical markers.

### A. Explainable & Physical Features (24 - 30 Dimensions)
*   **Source:** `extract_physical.py`, `extract_advanced.py`, `feature_engineering.py`.
*   **Key Features:**
    *   **Hough Line Count:** Captures continuous frequency lines.
    *   **Peak Counting (find_peaks):** Detects discrete energy bursts in X (frequency) and Y (time) projections.
    *   **Shannon Entropy:** Measures the "disorder" or information complexity (more objects usually = higher entropy).
    *   **Connected Components (Labeling):** A morphological "blob count" after thresholding.
    *   **PAPR (Peak-to-Average Power Ratio):** Signal clarity vs. noise floor.
    *   **Radon Transform Variance:** Captures angular dominance (useful for signals with specific drift/slope).

### B. Spatial & Energy Distribution Features (256 - 300+ Dimensions)
*   **Spectral Bins (256D):** Downsampling the spectrogram to a 16x8 grid and calculating **Mean** and **Variance** for each bin. This captures the spatial "Heatmap" of energy.
*   **Patch Statistics (42D):** 4x4 grid statistics (Mean/Std) and Frequency Band energy.
*   **Raw Projections (183D):** Direct X-axis (55D) and Y-axis (128D) energy sums.

### C. Dynamic Features (4 Dimensions)
*   **Spectral Flux:** Measures the rate of change in energy between time steps. High flux indicates intermittent or pulsed signals.

---

## 3. Model Performance & Strategy Analysis

### Promising Models
1.  **CatBoost Classifier (Multi-Class):** Best performance when combined with the 256D Heatmap + 24D Explainable features (`solution_v10.py`).
2.  **CatBoost Regressor (Ordinal Regression):** Treats labels as ordered counts. By rounding `clip(round(pred), 1, 5)`, it handles the "distance" between classes better than standard classification (`solution_v9.py`).
3.  **XGBoost:** High accuracy on the 20D "Comprehensive" set but requires careful tuning of depth.
4.  **SVM (OvO):** Good baseline but struggles with the high-dimensional heatmap features.

### Classification vs. Regression?
*   **The Verdict:** The task is **Ordinal Classification**. Treating it as regression (`solution_v9.py`) is often superior because a mistake between 2 and 3 objects is "less wrong" than a mistake between 2 and 5.

---

## 4. The "Perfected" Strategy (Roadmap)

### Step 1: Preprocessing is King
*   **Log Scaling:** Always use `np.log10(img + 1e-6)` to handle the dynamic range of radio signals.
*   **Background Subtraction:** Use Gaussian Filtering (`img - gaussian_filter(img, sigma=3)`) to remove stationary noise.
*   **Normalization:** Min-Max scale to [0, 1] after subtraction.

### Step 2: The "Super-Set" Feature Vector
Future agents should merge the following into one master `X_train`:
1.  **Spectral Bins (256D)** - Spatial Heatmap.
2.  **Advanced Physical (3D)** - Entropy, Blob Count, Peak Concentration.
3.  **Spectral Flux (4D)** - Intermittency markers.
4.  **Physical Stats (6D)** - Bandwidth, Spacing, PAPR.
*Total: ~270 Dimensions.*

### Step 3: Model Architecture
*   **Algorithm:** CatBoost. It handles the mix of high-dimensional raw energy features and low-dimensional physical counts better than XGBoost or LightGBM.
*   **Loss Function:** `MultiClass` for standard classification, or `RMSE` for Ordinal Regression.
*   **Cross-Validation:** Use 5-fold Stratified K-Fold to ensure the count distribution (1-5) is preserved in all folds.

---

## 5. Identified Challenges (Common Failure Modes)
*   **Harmonics:** Single objects with multiple frequency "lines" are sometimes counted as multiple objects. (Solution: use `spacing_regularity` feature).
*   **Low SNR:** Very faint signals are missed by the threshold-based features (entropy and spectral bins are more robust here).
*   **Class Confusion:** 3 vs 4 objects is the most common confusion.

---
**Report generated for future development cycles.**
