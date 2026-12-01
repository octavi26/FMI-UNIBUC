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
BASELINE = 1095
STEP = 57.5


def ExtractScores(warpedImg):
    hsv = cv2.cvtColor(warpedImg, cv2.COLOR_BGR2HSV)
    H = hsv[:, :, 0].astype(float)
    S = hsv[:, :, 1].astype(float)

    scores = []
    peaks = []
    for ci in range(6):
        cx = COLS_X[ci]
        th = TARGET_HUES[ci]

        bestScore = 0
        bestVal = -1
        bestY = BASELINE

        # Check each of the 19 score slots (0..18) in the column
        for s in range(19):
            y = round(BASELINE - s * STEP)
            hPatch = H[y - 15:y + 16, cx - 6:cx + 7]
            sPatch = S[y - 15:y + 16, cx - 6:cx + 7]

            diffH = np.minimum(np.abs(hPatch - th), 180.0 - np.abs(hPatch - th))
            val = float(np.mean(sPatch * (diffH < 25)))
            if val > bestVal:
                bestVal = val
                bestScore = s
                bestY = y

        scores.append(bestScore)
        peaks.append(bestY)

    return scores, peaks


if __name__ == '__main__':
    from alignment import extrage_careu

    testPath = os.path.join(BASE_DIR, "data", "antrenare", "table-scor", "0182.jpg")
    if len(sys.argv) > 1:
        testPath = sys.argv[1]

    img = cv2.imread(testPath)
    if img is not None:
        warped = extrage_careu(img, 500, 1200)
        scores, peaks = ExtractScores(warped)
        print(f"Isolated test ExtractScores for {testPath}:")
        print("Scores:", scores)
        print("Peaks:", peaks)
    else:
        print(f"Error loading {testPath}")
