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
    # plt.imshow(patch)
    # plt.show()

    if 9 <= h < 25:
        return 'O'
    elif 25 <= h < 43:
        return 'Y'
    elif 43 <= h < 80:
        return 'G'
    elif 80 <= h < 126:
        return 'B'
    elif 126 <= h < 161:
        return 'P'
    return 'R'

def patch(x, y, img, radius):
    ix, iy = round(x), round(y)
    return img[iy - radius:iy + radius + 1, ix - radius:ix + radius + 1]

def get_board_diff(prev_img, curr_img, radius=16):
    w_prev = extrage_careu(prev_img, 1000, 1000)
    w_curr = extrage_careu(curr_img, 1000, 1000)

    diff = cv2.absdiff(w_curr, w_prev)
    # plt.imshow(diff)
    # plt.show()
    diff = np.max(diff, axis=2)

    scores = {}
    for k, (x, y) in HEX_COORDS.items():
        if isinstance(k, int):
            scores[k] = float(np.mean(patch(x, y, diff, radius)))

    sorted_cells = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_c1 = sorted_cells[0][0]

    neighbours = [n for n in BOARD_GRAPH[best_c1]['neighbours'] if isinstance(n, int)]
    best_c2 = max(neighbours, key=lambda n: scores[n])

    c_first, c_second = sorted([best_c1, best_c2])

    result = []
    for c in (c_first, c_second):
        x, y = HEX_COORDS[c]
        col = classify_color(patch(x, y, w_curr, radius))
        result.append({"color": col, "cell": c})

    return tuple(result)


if __name__ == '__main__':
    p_path = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")
    c_path = os.path.join(BASE_DIR, "data", "antrenare", "table-joc", "1_01.jpg")

    p_img = cv2.imread(p_path)
    c_img = cv2.imread(c_path)
    diff = get_board_diff(p_img, c_img)
    print(f"Isolated test get_board_diff:\n{p_path} -> {c_path}\nResult: {diff}")
