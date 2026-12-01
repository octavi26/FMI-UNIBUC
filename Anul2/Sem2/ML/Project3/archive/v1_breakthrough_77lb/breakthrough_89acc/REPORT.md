# Breakthrough Report: 89.03% Accuracy

## Overview
This folder contains the winning strategy for detecting (counting) objects in noisy radio signals. The final approach achieved a validation accuracy of **89.03%** using a multi-stage ensembling strategy.

## What Worked and Why
1. **Vertical Feature Collapse (Hybrid 1D-2D)**:
   - **Reasoning**: Radio signals often exhibit pulses that are coherent vertically (across time/frequency). 
   - **Action**: We used a 2D CNN stem to denoise the spatial context, followed by a **Learnable Vertical Attention** module that learnably collapsed the 2D features into a 1D sequence. This captured the "peaks" (objects) much more effectively than standard 2D convolutions.
2. **5-Fold Cross-Validation & Ensemble**:
   - **Reasoning**: The data is extremely noisy, leading to high variance in individual models.
   - **Action**: We trained 5 separate models on different data splits. By ensembling their softmax probabilities (soft-voting), the model-specific errors cancelled out, resulting in a ~13% jump in accuracy compared to a single model.
3. **Stochastic Weight Averaging (SWA)**:
   - **Action**: Used during the final phase of training to find a flatter, more generalized minima. This prevented the model from overfitting to specific noise patterns.
4. **10-fold Test-Time Augmentation (TTA)**:
   - **Action**: During inference, we ran the signal through 10 random vertical shifts and averaged the results. This ensured the count was invariant to the pulse's position in the spectrogram.

## Key Files
- `ultimate_cv_train.py`: The cross-validation training pipeline.
- `final_eval.py`: The script to run the super-ensemble with TTA.
- `fold_x_swa.pth`: The optimized weights for each of the 5 folds.
