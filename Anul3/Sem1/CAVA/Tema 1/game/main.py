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
    from game.game import step
except (ModuleNotFoundError, ImportError):
    from game import step

try:
    from board.board_graph import load_board
except (ModuleNotFoundError, ImportError):
    from board_graph import load_board

try:
    from game.board_diff import get_board_diff
except (ModuleNotFoundError, ImportError):
    from board_diff import get_board_diff


def get_move_number(filepath):
    base = os.path.basename(filepath)
    name, _ = os.path.splitext(base)
    parts = name.split('_')
    if len(parts) >= 2 and parts[1].isdigit():
        return int(parts[1])
    return 0


def run_game(game_id, folder_path, empty_board_path=None, verbose=True):
    """
    Runs all moves for a single game and outputs the score after each image.
    """
    if empty_board_path is None:
        empty_board_path = os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")

    all_files = os.listdir(folder_path)
    image_files = [
        f for f in all_files
        if f.startswith(f"{game_id}_") and f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ]
    image_files.sort(key=get_move_number)

    if not image_files:
        if verbose:
            print(f"No images found for Game {game_id} in '{folder_path}'")
        return None

    grid = load_board()
    score_p1 = [0, 0, 0, 0, 0, 0]
    score_p2 = [0, 0, 0, 0, 0, 0]
    prev_img = cv2.imread(empty_board_path)

    for idx, img_name in enumerate(image_files, start=1):
        curr_img = cv2.imread(os.path.join(folder_path, img_name))
        changes = get_board_diff(prev_img, curr_img)

        # Alternating turns: Player 1 on odd moves, Player 2 on even moves
        if idx % 2 == 1:
            player = 1
            grid, score_p1 = step(grid, score_p1, changes)
            current_score = score_p1
        else:
            player = 2
            grid, score_p2 = step(grid, score_p2, changes)
            current_score = score_p2

        if verbose:
            print(f"{img_name}: {changes} -> P{player} Score: {current_score}")
        prev_img = curr_img

    if verbose:
        print(f"\nFinal Scores Game {game_id}: P1 = {score_p1}, P2 = {score_p2}")
    return score_p1, score_p2


if __name__ == '__main__':
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    else:
        folder = os.path.join(BASE_DIR, "data", "antrenare", "table-joc")

    if not os.path.exists(folder):
        alt_folder = os.path.join(BASE_DIR, folder)
        if os.path.exists(alt_folder):
            folder = alt_folder
        else:
            print(f"Folder not found: {folder}")
            sys.exit(1)

    game_ids = set()
    for f in os.listdir(folder):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')) and '_' in f:
            prefix = f.split('_')[0]
            if prefix.isdigit():
                game_ids.add(int(prefix))

    games = sorted(list(game_ids))
    if not games:
        print(f"No game images (e.g. 1_01.jpg) found in '{folder}'")
        sys.exit(1)

    print(f"Found {len(games)} games in '{folder}': {games}")

    for i, game_id in enumerate(games):
        print(f"\n================ GAME {game_id} ================")
        run_game(game_id, folder)

        if i < len(games) - 1:
            input("\nPress Enter to continue to next game...")
