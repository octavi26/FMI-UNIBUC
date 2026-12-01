import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def ValidateResults(predDir, gtDir):
    """
    Validates prediction files against ground-truth files according to the
    evaluation rules in Tema1.pdf:
    - 0.03 pts: Domino piece positions (pos1, pos2)
    - 0.02 pts: Domino piece tile colors (col1, col2)
    - 0.01 pts: Move points (kC tokens e.g. '1R' or '-')
    - 0.02 pts: Scoreboard candidate image matching (per move)
    Total: 0.08 pts per move -> 1.60 pts per game -> 8.00 pts for 5 games.
    """
    if not os.path.exists(predDir):
        print(f"Error: Predictions directory not found at '{predDir}'")
        return

    if not os.path.exists(gtDir):
        print(f"Error: Ground truth directory not found at '{gtDir}'")
        return

    # Find games present in ground truth
    gameIds = set()
    for f in os.listdir(gtDir):
        if f.lower().endswith('.txt') and '_' in f:
            prefix = f.split('_')[0]
            if prefix.isdigit():
                gameIds.add(int(prefix))

    games = sorted(list(gameIds))
    if not games:
        print(f"No ground truth game files found in '{gtDir}'")
        return

    totalPredPoints = 0.0
    totalMaxPoints = len(games) * 1.60
    failedGames = []

    print("================================================================================")
    print("                     INGENIOUS EVALUATION & VALIDATION                          ")
    print("================================================================================")
    print(f"Predictions directory: {predDir}")
    print(f"Ground truth directory: {gtDir}")
    print(f"Games to evaluate:     {games}\n")

    for gameId in games:
        mPos = 0
        mTiles = 0
        mScores = 0
        mTable = 0
        gameFailures = []

        # 1. Validate each move file (1..20)
        for move in range(1, 21):
            moveStr = f"{move:02d}"
            predFile = os.path.join(predDir, f"{gameId}_{moveStr}.txt")
            gtFile = os.path.join(gtDir, f"{gameId}_{moveStr}.txt")

            if not os.path.exists(predFile):
                gameFailures.append(f"Move {moveStr}: Missing prediction file '{predFile}'")
                continue

            if not os.path.exists(gtFile):
                gameFailures.append(f"Move {moveStr}: Missing ground truth file '{gtFile}'")
                continue

            with open(predFile, "r") as pf, open(gtFile, "r") as gf:
                pLines = [line.strip() for line in pf if line.strip()]
                gtLines = [line.strip() for line in gf if line.strip()]

            if len(pLines) < 2 or len(gtLines) < 2:
                gameFailures.append(f"Move {moveStr}: File format error (expected at least 2 lines)")
                continue

            # Compare positions and tile colors
            p1, c1 = pLines[0].split()
            p2, c2 = pLines[1].split()
            gtP1, gtC1 = gtLines[0].split()
            gtP2, gtC2 = gtLines[1].split()

            posOk = (p1 == gtP1 and p2 == gtP2)
            tilesOk = (c1 == gtC1 and c2 == gtC2)

            # Compare move score
            pSc = pLines[2].split() if len(pLines) > 2 else []
            gtSc = gtLines[2].split() if len(gtLines) > 2 else []
            scoreOk = (pSc == gtSc)

            if posOk:
                mPos += 1
            if tilesOk:
                mTiles += 1
            if scoreOk:
                mScores += 1

            if not (posOk and tilesOk and scoreOk):
                issues = []
                if not posOk:
                    issues.append(f"Positions (got: {p1},{p2} vs expected: {gtP1},{gtP2})")
                if not tilesOk:
                    issues.append(f"Tiles (got: {c1},{c2} vs expected: {gtC1},{gtC2})")
                if not scoreOk:
                    issues.append(f"Score (got: {pSc} vs expected: {gtSc})")
                gameFailures.append(f"Move {moveStr}: {', '.join(issues)}")

        # 2. Validate scoreboard mapping file
        predMapFile = os.path.join(predDir, f"{gameId}_mapare_table_scor.txt")
        gtMapFile = os.path.join(gtDir, f"{gameId}_mapare_table_scor.txt")

        if os.path.exists(predMapFile) and os.path.exists(gtMapFile):
            with open(predMapFile, "r") as pf, open(gtMapFile, "r") as gf:
                pMap = [line.strip().split() for line in pf if line.strip()]
                gtMap = [line.strip().split() for line in gf if line.strip()]

            for (bP, sP), (bGt, sGt) in zip(pMap, gtMap):
                if sP == sGt:
                    mTable += 1
                else:
                    gameFailures.append(f"Scoreboard Mapping ({bP}): got '{sP}' vs expected '{sGt}'")
        else:
            gameFailures.append(f"Missing mapping file '{predMapFile}' or '{gtMapFile}'")

        # Compute points and percentage for this game
        gamePoints = (0.03 * mPos) + (0.02 * mTiles) + (0.01 * mScores) + (0.02 * mTable)
        gamePct = (gamePoints / 1.60) * 100.0
        totalPredPoints += gamePoints

        isFailed = len(gameFailures) > 0 or gamePct < 100.0
        if isFailed:
            failedGames.append(gameId)
            statusTag = "[FAILED]"
        else:
            statusTag = "[PASSED]"

        print(f"Game {gameId}: {statusTag} {gamePoints:.2f} / 1.60 pts ({gamePct:.1f}%)")
        print(f"  Positions: {mPos}/20  |  Tiles: {mTiles}/20  |  Move Scores: {mScores}/20  |  Scoreboards: {mTable}/20")

        if gameFailures:
            print("  Discrepancies:")
            for issue in gameFailures:
                print(f"    - {issue}")
        print()

    # Overall Summary
    totalPct = (totalPredPoints / totalMaxPoints) * 100.0
    print("================================================================================")
    print("                                SUMMARY REPORT                                  ")
    print("================================================================================")
    print(f"TOTAL SCORE:      {totalPredPoints:.2f} / {totalMaxPoints:.2f} points ({totalPct:.2f}%)")

    if failedGames:
        print(f"GAMES THAT FAILED: Game {', Game '.join(str(g) for g in failedGames)}")
    else:
        print("GAMES THAT FAILED: None! (All games passed with 100% accuracy)")
    print("================================================================================\n")

    return totalPct, failedGames


if __name__ == '__main__':
    predPath = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "fisiere_solutie")
    gtPath = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")

    ValidateResults(predPath, gtPath)
