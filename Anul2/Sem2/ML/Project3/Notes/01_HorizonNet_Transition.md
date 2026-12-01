# Project Status: HorizonNet Transition

## Current State
- **Root Directory Cleaned**: Removed redundant scripts and temp files.
- **Archive**: All previous logic (Vertical CNN, 77% Kaggle LB version) is safely stored in `archive/v1_breakthrough_77lb/`.
- **New Architecture**: `model.py` now contains **HorizonNet**, which is purpose-built to detect horizontal lines using horizontal-first kernels and learnable gain (Gamma).
- **One Main Script**: `main.py` is now the single point of entry for training the 5-fold CV ensemble.
- **Constraints**: **ZERO** pretrained weights. 

## Next Steps
- Execute `python main.py` to begin the 5-fold training.
- The epoch count has been reduced to **60** to save time while maintaining accuracy via the new Ordinal Loss logic.
