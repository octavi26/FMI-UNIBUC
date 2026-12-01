COLOR_TO_POSITION = {
    "R": 0,
    "G": 1,
    "O": 2,
    "B": 3,
    "Y": 4,
    "P": 5,
}


def step(grid, score, changes):
    for change in changes:
        color = change["color"]
        cell = change["cell"]

        pts = 0
        for dir in range(6):
            next_cell = grid[cell]["neighbours"][dir]
            while next_cell and grid[next_cell]["color"] == color:
                pts += 1
                next_cell = grid[next_cell]["neighbours"][dir]

        score[COLOR_TO_POSITION[color]] += pts

    for change in changes:
        color = change["color"]
        cell = change["cell"]
        grid[cell]["color"] = color

    return (grid, score)


if __name__ == "__main__":
    import os
    import sys

    CUR_DIR = os.path.dirname(os.path.abspath(__file__))
    BASE_DIR = os.path.dirname(CUR_DIR)
    BOARD_DIR = os.path.join(BASE_DIR, "board")

    for p in (BASE_DIR, BOARD_DIR, CUR_DIR):
        if p not in sys.path:
            sys.path.insert(0, p)

    from board.board_graph import load_board

    grid = load_board()
    score = [0, 0, 0, 0, 0, 0]
    changes = (
        {"color": "R", "cell": 6},
        {"color": "R", "cell": 14},
    )
    grid, score = step(grid, score, changes)
    print("Isolated test step():")
    print("Changes:", changes)
    print("Updated score:", score)
