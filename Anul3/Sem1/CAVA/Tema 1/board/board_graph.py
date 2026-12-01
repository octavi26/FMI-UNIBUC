import json
import os
import sys

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)

for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

DEFAULT_JSON = os.path.join(CUR_DIR, "board_cells.json")


def LoadBoard(jsonPath=None):
    if jsonPath is None:
        jsonPath = DEFAULT_JSON

    with open(jsonPath, "r") as f:
        rawBoard = json.load(f)

    board = {}
    for key, data in rawBoard.items():
        cellId = int(key) if key.isdigit() else key
        board[cellId] = {
            "neighbours": list(data["neighbours"]),
            "color": data["color"],
        }

    return board


if __name__ == "__main__":
    grid = LoadBoard()
    print(f"Loaded board graph successfully: {len(grid)} keys.")
    print("Sample cell 6:", grid[6])
    print("Corner R:", grid["R"])
