COLOR_ORDER = ["R", "G", "O", "B", "Y", "P"]
COLOR_TO_POSITION = {c: i for i, c in enumerate(COLOR_ORDER)}


def CalculateMovePoints(grid, changes):
    movePts = {c: 0 for c in COLOR_ORDER}

    for change in changes:
        color = change["color"]
        cell = change["cell"]

        pts = 0
        for dir in range(6):
            nextCell = grid[cell]["neighbours"][dir]
            while nextCell and grid[nextCell]["color"] == color:
                pts += 1
                nextCell = grid[nextCell]["neighbours"][dir]

        movePts[color] += pts

    return movePts


def Step(grid, score, changes):
    movePts = CalculateMovePoints(grid, changes)
    for color, pts in movePts.items():
        score[COLOR_TO_POSITION[color]] += pts

    for change in changes:
        grid[change["cell"]]["color"] = change["color"]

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
