# Radio Signal Object Counting: Deep Data Analysis Report

## 1. Data Preprocessing & Signal Isolation
*   **Logarithmic Scaling:** Essential for compressing the wide dynamic range of RF signal intensities. Formula: $I_{norm} = \log_{10}(I + \epsilon)$.
*   **Adaptive Background Subtraction:** Utilizing a Gaussian filter ($\sigma=5$) to estimate the noise floor and stationary interference. Subtracting this baseline effectively isolates transient and stable signal lines.
*   **Normalization:** Min-Max scaling to $[0, 1]$ after background removal ensures feature consistency across varying gain levels.

## 2. Intra-Class Analysis (Variance within Labels)
*   **Low Structural Similarity (SSIM):** Mean SSIM within the same class ranges between **0.08 and 0.20**. This indicates extreme variance in:
    *   **Frequency Placement:** Signals are not fixed to specific bins.
    *   **Temporal Onset:** Burst start times vary randomly.
    *   **Noise Texture:** The "chaotic" nature of the noise floor is inconsistent even for samples with identical signal counts.
*   **Statistical Stability:** Variance ($Var \approx 0.02$) is consistent across labels, suggesting that the underlying noise process is stationary at a global level.

## 3. Inter-Class Analysis (Scaling & Interactions)
*   **Energy Scaling:** Total image energy (pixel sum) shows a weak positive correlation with the label. Mean energy increases from **~1720 (Label 1)** to **~1860 (Label 5)**. The non-linearity is likely due to signal overlap or fading.
*   **Complexity Progression:**
    *   **Shannon Entropy:** Increases monotonically from **3.81 (Label 1)** to **4.33 (Label 5)**. This is the most robust indicator of signal count.
    *   **Blob Density:** Morphological component analysis shows a significant jump between Label 1 (**6.7 blobs**) and Label 2 (**12.9 blobs**), stabilizing until Label 5 (**16.0 blobs**).
*   **Signal Overlap:** Higher counts (4-5) frequently exhibit signal crossing or near-proximity interference, which masks individual lines in standard Hough space.

## 4. Feature Extraction & Prototyping
*   **Hough Transform:** While theoretically sound for CW signals, the detected line count peaks at **1.9** for 5 signals. This suggests that low-SNR signals are often buried below the accumulation threshold.
*   **Spectral Flux:** The rate of change in energy across the time axis (Y) is higher in multi-signal environments, suggesting "burstiness" increases with count.

## Recommendations
1.  **Modeling Approach:** Adopt **Ordinal Regression** (e.g., CatBoost with RMSE or MAE loss). The clear progression in entropy and energy suggests that labels are not independent categories but ordered counts.
2.  **Feature Set:**
    *   **Global Entropy:** To capture overall complexity.
    *   **Spectral Bins (Heatmap):** 16x8 downsampling to capture energy distribution.
    *   **Hough Peak Variance:** To capture angular dominance without relying on hard counts.
3.  **Data Augmentation:** Since SSIM is low, random frequency shifts (horizontal roll) and time shifts (vertical roll) should be used to improve model robustness to signal placement.
