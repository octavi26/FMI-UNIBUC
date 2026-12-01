import os
import sys

# Ensure root and board folders are in sys.path
CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)
for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import cv2
from alignment import extrage_careu
from board.config import GetHexGrid
from board.utils_viz import ShowBoardGrid

if __name__ == '__main__':
    defaultImg = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")
    imgPath = sys.argv[1] if len(sys.argv) > 1 else defaultImg

    img = cv2.imread(imgPath)
    if img is None:
        print(f"Error: Could not load image at '{imgPath}'")
        sys.exit(1)

    warped = extrage_careu(img, 1000, 1000)
    coords = GetHexGrid()
    ShowBoardGrid(warped, coords, title=imgPath)
