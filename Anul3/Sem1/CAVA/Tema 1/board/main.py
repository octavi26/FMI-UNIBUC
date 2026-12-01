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
from board.config import get_hex_grid
from board.utils_viz import show_board_grid

if __name__ == '__main__':
    default_img = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")
    img_path = sys.argv[1] if len(sys.argv) > 1 else default_img

    img = cv2.imread(img_path)
    warped = extrage_careu(img, 1000, 1000)
    coords = get_hex_grid()
    show_board_grid(warped, _, title=img_path)
