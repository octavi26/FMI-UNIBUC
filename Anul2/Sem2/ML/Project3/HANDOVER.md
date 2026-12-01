# Project Handover: Radio Signal Object Detection

## Project Context
The goal of this project is to employ machine learning methods to detect (count) objects in noisy radio signals. The data consists of highly noisy spectrogram-like images (`128x55` pixels).

## Current Status & Achievements
We successfully pushed the validation accuracy from a baseline of ~50% to **89.03%** overnight on a local RTX 3060. 

## Directory Structure
The workspace has been cleaned and organized into three main folders:
1. **`breakthrough_89acc/`**: Contains the code and weights for the winning 89.03% super-ensemble.
   - `model.py`: The `DenseHybridNet` architecture.
   - `ultimate_cv_train.py`: The 5-fold CV training script.
   - `final_eval.py`: The evaluation script utilizing 10-fold TTA.
   - `fold_0_swa.pth` to `fold_4_swa.pth`: The optimized weights.
   - `REPORT.md`: Detailed explanation of the architecture.
2. **`previous_64acc/`**: Contains the baseline 64.60% vertical CNN model and its report.
3. **`archive/`**: Contains all other experimental scripts (Transformers, CORAL loss, etc.) and unused weights.

## Key Technical Discoveries
- **Architecture**: A 1D-2D Hybrid approach (`DenseHybridNet`) is optimal. It uses a 2D stem with vertical kernels (`7x1`), collapses the features into a 1D sequence using Learnable Vertical Attention, and processes them with a 1D DenseNet backbone.
- **Ensembling**: The massive accuracy jump came from training 5 folds, utilizing Stochastic Weight Averaging (SWA), and combining them during inference using Soft-Voting and 10-fold Test-Time Augmentation (TTA) via horizontal rolling.
- **Loss**: Treating the count as a Regression task with `HuberLoss` (and a secondary classification head) provided better ordinal relationships than pure classification.

## Instructions for the Next Agent
To continue the work:
1. Review the `breakthrough_89acc/REPORT.md` and `breakthrough_89acc/final_eval.py` to understand the inference pipeline.
2. The immediate next step is likely to generate predictions for the actual test set. You will need to adapt `final_eval.py` to iterate over `data/test.csv` and `data/test/` to output a `submission.csv` in the format specified by `data/sample_submission.csv`.

Last gemini agent session: 0d88c589-b25b-4787-b015-996df9af3d4b
