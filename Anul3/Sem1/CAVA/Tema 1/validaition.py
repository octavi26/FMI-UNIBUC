import sys
from validation import validate_results, BASE_DIR
import os

if __name__ == '__main__':
    pred_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "fisiere_solutie")
    gt_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")
    validate_results(pred_path, gt_path)
