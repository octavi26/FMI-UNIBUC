import os
import sys

# Ensure root directory is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from board.config import save_coords, DEFAULT_JSON
from board.board_graph import load_board


if __name__ == "__main__":
    save_coords(DEFAULT_JSON)
    graph = load_board()
