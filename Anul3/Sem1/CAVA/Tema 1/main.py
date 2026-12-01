import os
import sys
import json
from concurrent.futures import ThreadPoolExecutor

# Add module directories to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import cv2
from alignment import extrage_careu
from board.board_graph import load_board
from game.board_diff import get_board_diff
from score.detector import extract_scores

# Canonical color ordering for Ingenious
COLOR_ORDER = ["R", "G", "O", "B", "Y", "P"]
COLOR_TO_IDX = {"R": 0, "G": 1, "O": 2, "B": 3, "Y": 4, "P": 5}


def extract_single_scoreboard(args):
    """Worker function to align a scoreboard and extract its score vector."""
    filepath, filename = args
    img = cv2.imread(filepath)
    if img is None:
        return filename, [0, 0, 0, 0, 0, 0]
    warped = extrage_careu(img, 500, 1200)
    sc, _ = extract_scores(warped)
    return filename, sc


def scan_scoreboards(score_dir):
    """
    Extracts the 6-score vector [R, G, O, B, Y, P] for each candidate scoreboard
    image in the candidate directory using multi-threading.
    """
    files = sorted([
        f for f in os.listdir(score_dir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ])
    tasks = [(os.path.join(score_dir, f), f) for f in files]

    print(f"Scanning {len(files)} candidate scoreboard images in '{score_dir}'...")
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = dict(executor.map(extract_single_scoreboard, tasks))

    return results


def find_best_scoreboard_match(target_score, scor_db, used_set):
    """
    Finds the candidate scoreboard whose detected score best matches the target score.
    Prefers unused candidates to avoid reusing the same scoreboard image.
    """
    # 1. Exact match among unused candidates
    exact_unused = [name for name, sc in scor_db.items() if sc == target_score and name not in used_set]
    if exact_unused:
        return exact_unused[0]

    # 2. Exact match among any candidate
    exact_any = [name for name, sc in scor_db.items() if sc == target_score]
    if exact_any:
        return exact_any[0]

    # 3. Minimum L1 distance match as fallback
    def l1_dist(candidate_name):
        sc = scor_db[candidate_name]
        return sum(abs(sc[i] - target_score[i]) for i in range(6))

    candidates = [f for f in scor_db.keys() if f not in used_set]
    if not candidates:
        candidates = list(scor_db.keys())

    return min(candidates, key=l1_dist)


def calculate_move_points(grid, changes):
    """
    Calculates the points gained by placing the domino pieces according to
    the rules of Ingenious (ray-casting in 6 directions from each segment).
    """
    move_pts = {c: 0 for c in COLOR_ORDER}

    for change in changes:
        color = change["color"]
        cell = change["cell"]

        pts = 0
        for d in range(6):
            nxt = grid[cell]["neighbours"][d]
            while nxt and grid[nxt]["color"] == color:
                pts += 1
                nxt = grid[nxt]["neighbours"][d]

        move_pts[color] += pts

    return move_pts


def process_game(game_id, board_files, board_dir, output_dir, scor_db, empty_board_path):
    """
    Processes all 20 moves of a single game:
    - Generates <game>_<move>.txt with domino positions, colors, and move score.
    - Matches each move with the candidate scoreboard image.
    - Generates <game>_mapare_table_scor.txt.
    """
    grid = load_board()
    score_p1 = [0, 0, 0, 0, 0, 0]
    score_p2 = [0, 0, 0, 0, 0, 0]
    prev_img = cv2.imread(empty_board_path)

    used_scoreboards = set()
    table_mappings = []

    for idx, board_filename in enumerate(board_files, start=1):
        curr_board_path = os.path.join(board_dir, board_filename)
        curr_img = cv2.imread(curr_board_path)

        # 1. Detect domino changes against previous board image
        changes = get_board_diff(prev_img, curr_img)

        # 2. Calculate score points for this move
        move_pts = calculate_move_points(grid, changes)

        # Format line 3 of the move file (e.g. "1R", "1G 1Y", or "-" if 0 points)
        score_tokens = [f"{move_pts[c]}{c}" for c in COLOR_ORDER if move_pts[c] > 0]
        score_line = " ".join(score_tokens) if score_tokens else "-"

        # 3. Update cumulative score for the active player
        if idx % 2 == 1:
            player = 1
            for c, pts in move_pts.items():
                score_p1[COLOR_TO_IDX[c]] += pts
            current_player_score = list(score_p1)
        else:
            player = 2
            for c, pts in move_pts.items():
                score_p2[COLOR_TO_IDX[c]] += pts
            current_player_score = list(score_p2)

        # 4. Color the newly placed domino tiles on the board
        for change in changes:
            grid[change["cell"]]["color"] = change["color"]

        # 5. Write the move annotation file <game>_<move:02d>.txt
        move_name, _ = os.path.splitext(board_filename)
        out_txt_path = os.path.join(output_dir, f"{move_name}.txt")

        c1, c2 = changes[0], changes[1]
        with open(out_txt_path, "w") as f:
            f.write(f"{c1['cell']} {c1['color']}\n")
            f.write(f"{c2['cell']} {c2['color']}\n")
            f.write(f"{score_line}\n")

        # 6. Match active player's score to the candidate scoreboard image
        matched_score_img = find_best_scoreboard_match(current_player_score, scor_db, used_scoreboards)
        used_scoreboards.add(matched_score_img)
        table_mappings.append((board_filename, matched_score_img))

        prev_img = curr_img

        print(f"[{board_filename}] Domino: {c1['cell']} {c1['color']}, {c2['cell']} {c2['color']} | "
              f"Move: '{score_line}' | P{player} Total: {current_player_score} | Scoreboard: {matched_score_img}")

    # 7. Write <game>_mapare_table_scor.txt
    mapping_path = os.path.join(output_dir, f"{game_id}_mapare_table_scor.txt")
    with open(mapping_path, "w") as f:
        for b_name, s_name in table_mappings:
            f.write(f"{b_name}\t{s_name}\n")

    print(f"\nGame {game_id} complete. Final Scores: P1={score_p1}, P2={score_p2}")
    print(f"Saved {len(board_files)} move files and mapping to '{mapping_path}'\n")


def main():
    # Parse CLI arguments or use defaults
    board_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")
    score_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-scor")
    output_dir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE_DIR, "fisiere_solutie")
    empty_board_path = sys.argv[4] if len(sys.argv) > 4 else os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")

    os.makedirs(output_dir, exist_ok=True)

    print("==================================================")
    print("        INGENIOUS AUTOMATIC SCORE SYSTEM         ")
    print("==================================================")
    print(f"Board images:     {board_dir}")
    print(f"Scoreboard pool:  {score_dir}")
    print(f"Output directory: {output_dir}")
    print(f"Reference board:  {empty_board_path}")
    print("==================================================\n")

    # Step 1: Scan and extract scores from all candidate scoreboards
    scor_db = scan_scoreboards(score_dir)

    # Step 2: Discover and group game images
    board_files = [
        f for f in os.listdir(board_dir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png')) and '_' in f
    ]

    # Group by game ID
    games = {}
    for f in board_files:
        prefix = f.split('_')[0]
        if prefix.isdigit():
            gid = int(prefix)
            games.setdefault(gid, []).append(f)

    # Sort files inside each game by move number
    for gid in games:
        games[gid].sort(key=lambda x: int(x.split('_')[1].split('.')[0]) if x.split('_')[1].split('.')[0].isdigit() else 0)

    sorted_games = sorted(games.keys())
    print(f"Found {len(sorted_games)} games to process: {sorted_games}\n")

    # Step 3: Run pipeline for each game
    for gid in sorted_games:
        print(f"--- Processing Game {gid} ({len(games[gid])} moves) ---")
        process_game(gid, games[gid], board_dir, output_dir, scor_db, empty_board_path)

    print("==================================================")
    print("ALL GAMES PROCESSED SUCCESSFULLY!")
    print(f"Output files generated in '{output_dir}'.")
    print("==================================================")


if __name__ == '__main__':
    main()
