import os
import sys

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)
for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import cv2
from alignment import extrage_careu
from score.detector import ExtractScores
from score.utils_viz import ShowScoreboard

if __name__ == '__main__':
    if len(sys.argv) > 1:
        imgPath = sys.argv[1]
    else:
        imgPath = os.path.join(BASE_DIR, "data", "antrenare", "table-scor", "0182.jpg")

    img = cv2.imread(imgPath)
    if img is None:
        print(f"Error: Could not load image at '{imgPath}'")
        sys.exit(1)

    warped = extrage_careu(img, 500, 1200)
    scores, peaks = ExtractScores(warped)

    ShowScoreboard(warped, scores, peaks, title=imgPath)
    print(scores)
