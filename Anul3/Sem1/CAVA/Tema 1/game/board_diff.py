import json
import os
import sys
import cv2
import matplotlib.pyplot as plt
import numpy as np

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)
BOARD_DIR = os.path.join(BASE_DIR, "board")

for p in (BASE_DIR, BOARD_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from alignment import extrage_careu
from board.board_graph import load_board
from board.config import load_coords

HEX_COORDS = load_coords()
BOARD_GRAPH = load_board()


def classify_color(patch):
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    mask = hsv[:, :, 1] > 40
    h = np.median(hsv[:, :, 0][mask]) if np.any(mask) else np.median(hsv[:, :, 0])

    if h >= 165 or h <= 8:
        return 'R'
    elif 9 <= h <= 24:
        return 'O'
    elif 25 <= h <= 42:
        return 'Y'
    elif 43 <= h <= 75:
        return 'G'
    elif 85 <= h <= 125:
        return 'B'
    elif 130 <= h <= 160:
        return 'P'
    return 'R'


def get_board_diff(prev_img, curr_img, radius=12):
    if isinstance(prev_img, str):
        prev_img = cv2.imread(prev_img)
        if prev_img is None:
            raise FileNotFoundError(f"Could not load previous image at '{prev_img}'")

    if isinstance(curr_img, str):
        curr_img = cv2.imread(curr_img)
        if curr_img is None:
            raise FileNotFoundError(f"Could not load current image at '{curr_img}'")

    w_prev = extrage_careu(prev_img, 1000, 1000)
    w_curr = extrage_careu(curr_img, 1000, 1000)

    diff = np.max(cv2.absdiff(w_curr, w_prev), axis=2)

    scores = {}
    for k, (x, y) in HEX_COORDS.items():
        if isinstance(k, int):
            ix, iy = int(round(x)), int(round(y))
            patch = diff[iy - radius:iy + radius + 1, ix - radius:ix + radius + 1]
            scores[k] = float(np.mean(patch))

    sorted_cells = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_c1 = sorted_cells[0][0]

    neighbours = [n for n in BOARD_GRAPH[best_c1]['neighbours'] if isinstance(n, int)]
    best_c2 = max(neighbours, key=lambda n: scores[n])

    c_first, c_second = sorted([best_c1, best_c2])

    result = []
    for c in (c_first, c_second):
        x, y = HEX_COORDS[c]
        ix, iy = int(round(x)), int(round(y))
        cell_patch = w_curr[iy - radius:iy + radius + 1, ix - radius:ix + radius + 1]
        col = classify_color(cell_patch)
        result.append({"color": col, "cell": c})

    return tuple(result)


if __name__ == '__main__':
    if len(sys.argv) > 2:
        p_path, c_path = sys.argv[1], sys.argv[2]
    else:
        p_path = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")
        c_path = os.path.join(BASE_DIR, "data", "antrenare", "table-joc", "1_01.jpg")

    diff = get_board_diff(p_path, c_path)
    print(f"Isolated test get_board_diff:\n{p_path} -> {c_path}\nResult: {diff}")
