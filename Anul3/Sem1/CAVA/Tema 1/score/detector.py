import os
import sys
import cv2
import numpy as np

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)

for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

# 6 columns in canonical order: R, G, O, B, Y, P
COLS_X = [75, 146, 218, 289, 360, 431]
TARGET_HUES = [0, 68, 15, 110, 28, 140]
BASELINES = [1095, 1095, 1092, 1095, 1096, 1095]
STEP = 57.5


def extract_scores(warped_img):
    hsv = cv2.cvtColor(warped_img, cv2.COLOR_BGR2HSV)
    H = hsv[:, :, 0].astype(float)
    S = hsv[:, :, 1].astype(float)

    scores = []
    peaks = []
    for ci in range(6):
        cx = COLS_X[ci]
        th = TARGET_HUES[ci]

        best_score = 0
        best_val = -1
        best_y = int(BASELINES[ci])

        # Check each of the 19 score slots (0..18) in the column
        for s in range(19):
            y = int(round(BASELINES[ci] - s * STEP))
            h_patch = H[y - 15:y + 16, cx - 6:cx + 7]
            s_patch = S[y - 15:y + 16, cx - 6:cx + 7]

            diff_h = np.minimum(np.abs(h_patch - th), 180.0 - np.abs(h_patch - th))
            val = float(np.mean(s_patch * (diff_h < 25)))
            if val > best_val:
                best_val = val
                best_score = s
                best_y = y

        scores.append(best_score)
        peaks.append(best_y)

    return scores, peaks


if __name__ == '__main__':
    from alignment import extrage_careu

    test_path = os.path.join(BASE_DIR, "data", "antrenare", "table-scor", "0182.jpg")
    if len(sys.argv) > 1:
        test_path = sys.argv[1]

    img = cv2.imread(test_path)
    if img is not None:
        warped = extrage_careu(img, 500, 1200)
        scores, peaks = extract_scores(warped)
        print(f"Isolated test extract_scores for {test_path}:")
        print("Scores:", scores)
        print("Peaks:", peaks)
    else:
        print(f"Error loading {test_path}")
