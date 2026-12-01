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
from board.board_graph import LoadBoard
from board.config import LoadCoords

HEX_COORDS = LoadCoords()
BOARD_GRAPH = LoadBoard()


def ClassifyColor(patchImg):
    hsv = cv2.cvtColor(patchImg, cv2.COLOR_BGR2HSV)
    mask = hsv[:, :, 1] > 40
    h = np.median(hsv[:, :, 0][mask]) if np.any(mask) else np.median(hsv[:, :, 0])
    plt.imshow(cv2.cvtColor(patchImg * mask[:, :, None], cv2.COLOR_BGR2RGB))
    plt.show()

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


def Patch(x, y, img, radius):
    ix, iy = round(x), round(y)
    return img[iy - radius:iy + radius + 1, ix - radius:ix + radius + 1]


def GetBoardDiff(prevImg, currImg, radius=16):
    wPrev = extrage_careu(prevImg, 1000, 1000)
    wCurr = extrage_careu(currImg, 1000, 1000)

    diff = cv2.absdiff(wCurr, wPrev)
    diff = np.max(diff, axis=2)

    scores = {}
    for k, (x, y) in HEX_COORDS.items():
        if isinstance(k, int):
            scores[k] = float(np.mean(Patch(x, y, diff, radius)))

    sortedCells = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    bestC1 = sortedCells[0][0]

    neighbours = [n for n in BOARD_GRAPH[bestC1]['neighbours'] if isinstance(n, int)]
    bestC2 = max(neighbours, key=lambda n: scores[n])

    cFirst, cSecond = sorted([bestC1, bestC2])

    result = []
    for c in (cFirst, cSecond):
        x, y = HEX_COORDS[c]
        col = ClassifyColor(Patch(x, y, wCurr, radius))
        result.append({"color": col, "cell": c})

    return tuple(result)


if __name__ == '__main__':
    pPath = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")
    cPath = os.path.join(BASE_DIR, "data", "antrenare", "table-joc", "1_01.jpg")

    pImg = cv2.imread(pPath)
    cImg = cv2.imread(cPath)
    diff = GetBoardDiff(pImg, cImg)
    print(f"Isolated test GetBoardDiff:\n{pPath} -> {cPath}\nResult: {diff}")
