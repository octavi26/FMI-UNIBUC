import os
import sys
import cv2

CUR_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CUR_DIR)
BOARD_DIR = os.path.join(BASE_DIR, "board")

for path in (BASE_DIR, BOARD_DIR, CUR_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

try:
    from game.game import Step
except (ModuleNotFoundError, ImportError):
    from game import Step

try:
    from board.board_graph import LoadBoard
except (ModuleNotFoundError, ImportError):
    from board_graph import LoadBoard

try:
    from game.board_diff import GetBoardDiff
except (ModuleNotFoundError, ImportError):
    from board_diff import GetBoardDiff


def GetMoveNumber(filepath):
    base = os.path.basename(filepath)
    name, _ = os.path.splitext(base)
    parts = name.split('_')
    if len(parts) >= 2 and parts[1].isdigit():
        return int(parts[1])
    return 0


def RunGame(gameId, folderPath, emptyBoardPath=None, verbose=True):
    """
    Runs all moves for a single game and outputs the score after each image.
    """
    if emptyBoardPath is None:
        emptyBoardPath = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")

    allFiles = os.listdir(folderPath)
    imageFiles = [
        f for f in allFiles
        if f.startswith(f"{gameId}_") and f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ]
    imageFiles.sort(key=GetMoveNumber)

    if not imageFiles:
        if verbose:
            print(f"No images found for Game {gameId} in '{folderPath}'")
        return None

    grid = LoadBoard()
    scoreP1 = [0, 0, 0, 0, 0, 0]
    scoreP2 = [0, 0, 0, 0, 0, 0]
    prevImg = cv2.imread(emptyBoardPath)

    for idx, imgName in enumerate(imageFiles, start=1):
        currImg = cv2.imread(os.path.join(folderPath, imgName))
        changes = GetBoardDiff(prevImg, currImg)

        # Alternating turns: Player 1 on odd moves, Player 2 on even moves
        if idx % 2 == 1:
            player = 1
            grid, scoreP1 = Step(grid, scoreP1, changes)
            currentScore = scoreP1
        else:
            player = 2
            grid, scoreP2 = Step(grid, scoreP2, changes)
            currentScore = scoreP2

        if verbose:
            print(f"{imgName}: {changes} -> P{player} Score: {currentScore}")
        prevImg = currImg

    if verbose:
        print(f"\nFinal Scores Game {gameId}: P1 = {scoreP1}, P2 = {scoreP2}")
    return scoreP1, scoreP2


if __name__ == '__main__':
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        folder = os.path.join(BASE_DIR, "data", "antrenare", "table-joc")

    if not os.path.exists(folder):
        altFolder = os.path.join(BASE_DIR, folder)
        if os.path.exists(altFolder):
            folder = altFolder
        else:
            print(f"Folder not found: {folder}")
            sys.exit(1)

    gameIds = set()
    for f in os.listdir(folder):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')) and '_' in f:
            prefix = f.split('_')[0]
            if prefix.isdigit():
                gameIds.add(int(prefix))

    games = sorted(list(gameIds))
    if not games:
        print(f"No game images (e.g. 1_01.jpg) found in '{folder}'")
        sys.exit(1)

    print(f"Found {len(games)} games in '{folder}': {games}")

    for i, gameId in enumerate(games):
        print(f"\n================ GAME {gameId} ================")
        RunGame(gameId, folder)

        if i < len(games) - 1:
            input("\nPress Enter to continue to next game...")
