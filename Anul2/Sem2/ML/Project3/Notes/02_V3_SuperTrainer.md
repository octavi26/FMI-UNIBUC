# Notes 02: V3 Super-Trainer

## Objective
Push the model from the 73% baseline to the 78-80% threshold using advanced training strategies while strictly adhering to the "No Pretrained Models" constraint.

## Enhancements
1. **Multi-Scale Dual-Stream Stem (`V3Net`)**:
   - Branch A: `(1, 15)` for horizontal lines.
   - Branch B: `(15, 1)` for vertical noise/spikes.
   - Branch C: `(3, 3)` for generic spatial context.
   - Branch D: `(7, 7)` for broad context.
   - This makes the stem highly robust to varying noise orientations without relying on external datasets.

2. **Dual-Head Loss Engine**:
   - **Ordinal Head**: Predicts binary thresholds (`>1`, `>2`, etc.).
   - **Regression Head**: Predicts continuous float (Huber Loss).
   - *Total Loss* = Ordinal + 0.5 * Regression. This anchors the model's numerical understanding.

3. **Pseudo-Labeling**:
   - Injecting the 5,500 samples from `submission_v2.csv` directly into the training sets of the 5 folds.
   - Validation sets remain strictly original, clean data to prevent leakage.
   - This doubles the dataset size.

4. **Stochastic Weight Averaging (SWA)**:
   - Activated at epoch 75 (out of 100).
   - Finds a flatter, wider minimum to improve test-set generalization.

## Execution
- Running via Modal using A10G GPUs (Parallel 5 Folds).
- Adjusted timeout to 7200s (2 hours) to account for doubled dataset and 100 epochs.
