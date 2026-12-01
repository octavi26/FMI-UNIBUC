import json
import os

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_JSON = os.path.join(CUR_DIR, "hex_coordinates.json")

# Board dimensions and calibrated grid parameters
BOARD_SIZE = 1000
CENTER_X = 503.2
CENTER_Y = 496.6
DX = 53.2
DY = 46.1
RIGHT_DRIFT = 0.35

# 11 rows of the Ingenious board
ROW_COUNTS = [6, 7, 8, 9, 10, 11, 10, 9, 8, 7, 6]

# (row, col) positions of the 6 starting color corners
STAR_POSITIONS = {
    (0, 0): "R",
    (0, 5): "G",
    (5, 0): "P",
    (5, 10): "B",
    (10, 0): "Y",
    (10, 5): "O",
}


def GetHexGrid():
    coords = {}
    playableIdx = 1
    starItems = {}

    for r, count in enumerate(ROW_COUNTS):
        y = round(CENTER_Y + (r - 5) * DY, 2)
        colMid = (count - 1) / 2

        for c in range(count):
            offset = c - colMid
            x = CENTER_X + offset * DX

            if offset > 0:
                x -= RIGHT_DRIFT * offset

            x = round(x, 2)
            pos = (r, c)

            if pos in STAR_POSITIONS:
                starItems[STAR_POSITIONS[pos]] = [x, y]
            else:
                coords[playableIdx] = [x, y]
                playableIdx += 1

    coords.update(starItems)
    return coords


def SaveCoords(filepath=None):
    if filepath is None:
        filepath = DEFAULT_JSON
    coords = GetHexGrid()
    with open(filepath, "w") as f:
        json.dump(coords, f, indent=2)


def LoadCoords(filepath=None):
    if filepath is None:
        filepath = DEFAULT_JSON
    with open(filepath, "r") as f:
        raw = json.load(f)
    return {int(k) if k.isdigit() else k: v for k, v in raw.items()}
