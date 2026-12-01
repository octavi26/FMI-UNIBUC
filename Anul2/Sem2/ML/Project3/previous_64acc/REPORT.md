# Previous Best: 64.60% Accuracy

## Overview
This folder contains the 64.60% accuracy attempt, which served as the baseline for further ensembling. It was the best single-model performance using a regression-based approach.

## Key Insights
1. **Vertical Context Kernels (7x1)**:
   - This was the first major breakthrough. By switching from standard square kernels (3x3) to vertical-focused kernels (7x1), the model began to recognize the structural pulses in the noisy radio band.
2. **Regression as Ordinal Capture**:
   - Treating the count task as regression (with `HuberLoss`) instead of categorical classification allowed the model to leverage the numerical relationship between classes (e.g., 3 is closer to 4 than 1). This provided more stable gradients early in training.
3. **Label Jittering**:
   - We used small offsets on the regression targets (e.g., training with 2.9 instead of 3.0) to smooth the decision boundaries, which helped the model generalize in the presence of noise.

## Key Files
- `squeeze_train.py`: The training script for this baseline.
- `best_model_squeeze.pth`: The model weights.
