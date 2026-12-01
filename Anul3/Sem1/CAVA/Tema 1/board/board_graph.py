import json
import os
import sys

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)

for p in (BASE_DIR, CUR_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

DEFAULT_JSON = os.path.join(CUR_DIR, "board_cells.json")


def load_board(json_path=None):
    if json_path is None:
        json_path = DEFAULT_JSON

    with open(json_path, "r") as f:
        raw_board = json.load(f)

    board = {}
    for key, data in raw_board.items():
        cell_id = int(key) if key.isdigit() else key
        board[cell_id] = {
            "neighbours": list(data["neighbours"]),
            "color": data["color"],
        }

    return board


if __name__ == "__main__":
    grid = load_board()
    print(f"Loaded board graph successfully: {len(grid)} keys.")
    print("Sample cell 6:", grid[6])
    print("Corner R:", grid["R"])
