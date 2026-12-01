import os
import sys

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)
for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import cv2
from alignment import extrage_careu
from score.detector import extract_scores
from score.utils_viz import show_scoreboard

if __name__ == '__main__':
    if len(sys.argv) > 1:
        img_path = sys.argv[1]
    else:
        img_path = os.path.join(BASE_DIR, "data", "antrenare", "table-scor", "0182.jpg")

    img = cv2.imread(img_path)
    if img is None:
        print(f"Error: Could not load image at '{img_path}'")
        sys.exit(1)

    warped = extrage_careu(img, 500, 1200)
    scores, peaks = extract_scores(warped)

    show_scoreboard(warped, scores, peaks, title=img_path)
    print(scores)
