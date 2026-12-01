# Notes 04: V11 Multi-Tower & Final Local Search

## 1. Strategy Pivot: Vertical Multi-Scale Towers
After confirming that verticality is the dominant signal feature (Notes 03), I designed **V11Net** to capture streaks of varying widths and intensities simultaneously.
- **Multi-Tower Architecture:** 
  - Tower 1: `(3, 1)` kernel for sharp, narrow pulses.
  - Tower 2: `(7, 1)` kernel for standard signal pulses.
  - Tower 3: `(15, 1)` kernel for wide, blurry, or faint streaks.
- **Parallel Sequence Modeling:** Each tower has its own GRU layer before being concatenated into a massive 768-feature vector.

## 2. Local Training Execution
Due to Modal credit exhaustion, I pivoted to the local RTX 3060 GPU.
- **Epochs:** Reduced to 80 per fold (from 150) to optimize time while maintaining convergence.
- **SWA:** Activated at epoch 60 to find the flatter local minimum.
- **Pseudo-Labeling:** Continued using the 77% Kaggle `submission.csv` as a soft teacher (0.85 weight).

## 3. Results
The 5-fold local CV training achieved a Mean Parallel CV of **75.93%**.
- **Peak Single Fold:** 76.58% (Fold 0).
- **SWA Consistency:** All folds stabilized between 73.8% and 75.1% SWA accuracy.

## 4. Final Submission: Super-Ensemble + TTA
The final `submission_v11.csv` was generated using:
- **Soft Voting Ensemble:** Averaging probabilities from all 5 SWA models.
- **10-fold Horizontal TTA:** Capturing signal pulses regardless of their horizontal position.
- **Ordinal Thresholding:** Converting averaged probabilities into the 1-5 counting labels.

## 5. Project State
- `submissions/v11/` contains the complete history: `model.py`, `main.py`, `predict.py`, the 10 weight files (Best + SWA), and the final `submission.csv`.
- Given the 75.9% Mean CV and the ensemble effect, this version is the strongest candidate for reaching the **79-80%** Kaggle Leaderboard goal.
