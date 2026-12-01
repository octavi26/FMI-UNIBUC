import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def validate_results(pred_dir, gt_dir):
    """
    Validates prediction files against ground-truth files according to the
    evaluation rules in Tema1.pdf:
    - 0.03 pts: Domino piece positions (pos1, pos2)
    - 0.02 pts: Domino piece tile colors (col1, col2)
    - 0.01 pts: Move points (kC tokens e.g. '1R' or '-')
    - 0.02 pts: Scoreboard candidate image matching (per move)
    Total: 0.08 pts per move -> 1.60 pts per game -> 8.00 pts for 5 games.
    """
    if not os.path.exists(pred_dir):
        print(f"Error: Predictions directory not found at '{pred_dir}'")
        return

    if not os.path.exists(gt_dir):
        print(f"Error: Ground truth directory not found at '{gt_dir}'")
        return

    # Find games present in ground truth
    game_ids = set()
    for f in os.listdir(gt_dir):
        if f.lower().endswith('.txt') and '_' in f:
            prefix = f.split('_')[0]
            if prefix.isdigit():
                game_ids.add(int(prefix))

    games = sorted(list(game_ids))
    if not games:
        print(f"No ground truth game files found in '{gt_dir}'")
        return

    total_pred_points = 0.0
    total_max_points = len(games) * 1.60
    failed_games = []

    print("================================================================================")
    print("                     INGENIOUS EVALUATION & VALIDATION                          ")
    print("================================================================================")
    print(f"Predictions directory: {pred_dir}")
    print(f"Ground truth directory: {gt_dir}")
    print(f"Games to evaluate:     {games}\n")

    for game_id in games:
        m_pos = 0
        m_tiles = 0
        m_scores = 0
        m_table = 0
        game_failures = []

        # 1. Validate each move file (1..20)
        for move in range(1, 21):
            move_str = f"{move:02d}"
            pred_file = os.path.join(pred_dir, f"{game_id}_{move_str}.txt")
            gt_file = os.path.join(gt_dir, f"{game_id}_{move_str}.txt")

            if not os.path.exists(pred_file):
                game_failures.append(f"Move {move_str}: Missing prediction file '{pred_file}'")
                continue

            if not os.path.exists(gt_file):
                game_failures.append(f"Move {move_str}: Missing ground truth file '{gt_file}'")
                continue

            with open(pred_file, "r") as pf, open(gt_file, "r") as gf:
                p_lines = [line.strip() for line in pf if line.strip()]
                gt_lines = [line.strip() for line in gf if line.strip()]

            if len(p_lines) < 2 or len(gt_lines) < 2:
                game_failures.append(f"Move {move_str}: File format error (expected at least 2 lines)")
                continue

            # Compare positions and tile colors
            p1, c1 = p_lines[0].split()
            p2, c2 = p_lines[1].split()
            gt_p1, gt_c1 = gt_lines[0].split()
            gt_p2, gt_c2 = gt_lines[1].split()

            pos_ok = (p1 == gt_p1 and p2 == gt_p2)
            tiles_ok = (c1 == gt_c1 and c2 == gt_c2)

            # Compare move score
            p_sc = p_lines[2].split() if len(p_lines) > 2 else []
            gt_sc = gt_lines[2].split() if len(gt_lines) > 2 else []
            score_ok = (p_sc == gt_sc)

            if pos_ok:
                m_pos += 1
            if tiles_ok:
                m_tiles += 1
            if score_ok:
                m_scores += 1

            if not (pos_ok and tiles_ok and score_ok):
                issues = []
                if not pos_ok:
                    issues.append(f"Positions (got: {p1},{p2} vs expected: {gt_p1},{gt_p2})")
                if not tiles_ok:
                    issues.append(f"Tiles (got: {c1},{c2} vs expected: {gt_c1},{gt_c2})")
                if not score_ok:
                    issues.append(f"Score (got: {p_sc} vs expected: {gt_sc})")
                game_failures.append(f"Move {move_str}: {', '.join(issues)}")

        # 2. Validate scoreboard mapping file
        pred_map_file = os.path.join(pred_dir, f"{game_id}_mapare_table_scor.txt")
        gt_map_file = os.path.join(gt_dir, f"{game_id}_mapare_table_scor.txt")

        if os.path.exists(pred_map_file) and os.path.exists(gt_map_file):
            with open(pred_map_file, "r") as pf, open(gt_map_file, "r") as gf:
                p_map = [line.strip().split() for line in pf if line.strip()]
                gt_map = [line.strip().split() for line in gf if line.strip()]

            for (b_p, s_p), (b_gt, s_gt) in zip(p_map, gt_map):
                if s_p == s_gt:
                    m_table += 1
                else:
                    game_failures.append(f"Scoreboard Mapping ({b_p}): got '{s_p}' vs expected '{s_gt}'")
        else:
            game_failures.append(f"Missing mapping file '{pred_map_file}' or '{gt_map_file}'")

        # Compute points and percentage for this game
        game_points = (0.03 * m_pos) + (0.02 * m_tiles) + (0.01 * m_scores) + (0.02 * m_table)
        game_pct = (game_points / 1.60) * 100.0
        total_pred_points += game_points

        is_failed = len(game_failures) > 0 or game_pct < 100.0
        if is_failed:
            failed_games.append(game_id)
            status_tag = "[FAILED]"
        else:
            status_tag = "[PASSED]"

        print(f"Game {game_id}: {status_tag} {game_points:.2f} / 1.60 pts ({game_pct:.1f}%)")
        print(f"  Positions: {m_pos}/20  |  Tiles: {m_tiles}/20  |  Move Scores: {m_scores}/20  |  Scoreboards: {m_table}/20")

        if game_failures:
            print("  Discrepancies:")
            for issue in game_failures:
                print(f"    - {issue}")
        print()

    # Overall Summary
    total_pct = (total_pred_points / total_max_points) * 100.0
    print("================================================================================")
    print("                                SUMMARY REPORT                                  ")
    print("================================================================================")
    print(f"TOTAL SCORE:      {total_pred_points:.2f} / {total_max_points:.2f} points ({total_pct:.2f}%)")

    if failed_games:
        print(f"GAMES THAT FAILED: Game {', Game '.join(str(g) for g in failed_games)}")
    else:
        print("GAMES THAT FAILED: None! (All games passed with 100% accuracy)")
    print("================================================================================\n")

    return total_pct, failed_games


if __name__ == '__main__':
    pred_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "fisiere_solutie")
    gt_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")

    validate_results(pred_path, gt_path)
