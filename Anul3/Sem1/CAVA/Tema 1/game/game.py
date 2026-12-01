COLOR_TO_POSITION = {
    "R": 0,
    "G": 1,
    "O": 2,
    "B": 3,
    "Y": 4,
    "P": 5,
}


def Step(grid, score, changes):
    for change in changes:
        color = change["color"]
        cell = change["cell"]

        pts = 0
        for dir in range(6):
            nextCell = grid[cell]["neighbours"][dir]
            while nextCell and grid[nextCell]["color"] == color:
                pts += 1
                nextCell = grid[nextCell]["neighbours"][dir]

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

    from board.board_graph import LoadBoard

    grid = LoadBoard()
    score = [0, 0, 0, 0, 0, 0]
    changes = (
        {"color": "R", "cell": 6},
        {"color": "R", "cell": 14},
    )
    grid, score = Step(grid, score, changes)
    print("Isolated test Step():")
    print("Changes:", changes)
    print("Updated score:", score)
