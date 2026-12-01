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
from board.board_graph import LoadBoard
from game.board_diff import GetBoardDiff
from score.detector import ExtractScores

# Canonical color ordering for Ingenious
COLOR_ORDER = ["R", "G", "O", "B", "Y", "P"]
COLOR_TO_IDX = {"R": 0, "G": 1, "O": 2, "B": 3, "Y": 4, "P": 5}


def ExtractSingleScoreboard(args):
    """Worker function to align a scoreboard and extract its score vector."""
    filepath, filename = args
    img = cv2.imread(filepath)
    if img is None:
        return filename, [0, 0, 0, 0, 0, 0]
    warped = extrage_careu(img, 500, 1200)
    sc, _ = ExtractScores(warped)
    return filename, sc


def ScanScoreboards(scoreDir):
    """
    Extracts the 6-score vector [R, G, O, B, Y, P] for each candidate scoreboard
    image in the candidate directory using multi-threading.
    """
    files = sorted([
        f for f in os.listdir(scoreDir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ])
    tasks = [(os.path.join(scoreDir, f), f) for f in files]

    print(f"Scanning {len(files)} candidate scoreboard images in '{scoreDir}'...")
    with ThreadPoolExecutor(max_workers=8) as executor:
        results = dict(executor.map(ExtractSingleScoreboard, tasks))

    return results


def FindBestScoreboardMatch(targetScore, scorDb, usedSet):
    """
    Finds the candidate scoreboard whose detected score best matches the target score.
    Prefers unused candidates to avoid reusing the same scoreboard image.
    """
    # 1. Exact match among unused candidates
    exactUnused = [name for name, sc in scorDb.items() if sc == targetScore and name not in usedSet]
    if exactUnused:
        return exactUnused[0]

    # 2. Exact match among any candidate
    exactAny = [name for name, sc in scorDb.items() if sc == targetScore]
    if exactAny:
        return exactAny[0]

    # 3. Minimum L1 distance match as fallback
    def L1Dist(candidateName):
        sc = scorDb[candidateName]
        return sum(abs(sc[i] - targetScore[i]) for i in range(6))

    candidates = [f for f in scorDb.keys() if f not in usedSet]
    if not candidates:
        candidates = list(scorDb.keys())

    return min(candidates, key=L1Dist)


def CalculateMovePoints(grid, changes):
    """
    Calculates the points gained by placing the domino pieces according to
    the rules of Ingenious (ray-casting in 6 directions from each segment).
    """
    movePts = {c: 0 for c in COLOR_ORDER}

    for change in changes:
        color = change["color"]
        cell = change["cell"]

        pts = 0
        for d in range(6):
            nxt = grid[cell]["neighbours"][d]
            while nxt and grid[nxt]["color"] == color:
                pts += 1
                nxt = grid[nxt]["neighbours"][d]

        movePts[color] += pts

    return movePts


def ProcessGame(gameId, boardFiles, boardDir, outputDir, scorDb, emptyBoardPath):
    """
    Processes all 20 moves of a single game:
    - Generates <game>_<move>.txt with domino positions, colors, and move score.
    - Matches each move with the candidate scoreboard image.
    - Generates <game>_mapare_table_scor.txt.
    """
    grid = LoadBoard()
    scoreP1 = [0, 0, 0, 0, 0, 0]
    scoreP2 = [0, 0, 0, 0, 0, 0]
    prevImg = cv2.imread(emptyBoardPath)

    usedScoreboards = set()
    tableMappings = []

    for idx, boardFilename in enumerate(boardFiles, start=1):
        currBoardPath = os.path.join(boardDir, boardFilename)
        currImg = cv2.imread(currBoardPath)

        # 1. Detect domino changes against previous board image
        changes = GetBoardDiff(prevImg, currImg)

        # 2. Calculate score points for this move
        movePts = CalculateMovePoints(grid, changes)

        # Format line 3 of the move file (e.g. "1R", "1G 1Y", or "-" if 0 points)
        scoreTokens = [f"{movePts[c]}{c}" for c in COLOR_ORDER if movePts[c] > 0]
        scoreLine = " ".join(scoreTokens) if scoreTokens else "-"

        # 3. Update cumulative score for the active player
        if idx % 2 == 1:
            player = 1
            for c, pts in movePts.items():
                scoreP1[COLOR_TO_IDX[c]] += pts
            currentPlayerScore = list(scoreP1)
        else:
            player = 2
            for c, pts in movePts.items():
                scoreP2[COLOR_TO_IDX[c]] += pts
            currentPlayerScore = list(scoreP2)

        # 4. Color the newly placed domino tiles on the board
        for change in changes:
            grid[change["cell"]]["color"] = change["color"]

        # 5. Write the move annotation file <game>_<move:02d>.txt
        moveName, _ = os.path.splitext(boardFilename)
        outTxtPath = os.path.join(outputDir, f"{moveName}.txt")

        c1, c2 = changes[0], changes[1]
        with open(outTxtPath, "w") as f:
            f.write(f"{c1['cell']} {c1['color']}\n")
            f.write(f"{c2['cell']} {c2['color']}\n")
            f.write(f"{scoreLine}\n")

        # 6. Match active player's score to the candidate scoreboard image
        matchedScoreImg = FindBestScoreboardMatch(currentPlayerScore, scorDb, usedScoreboards)
        usedScoreboards.add(matchedScoreImg)
        tableMappings.append((boardFilename, matchedScoreImg))

        prevImg = currImg

        print(f"[{boardFilename}] Domino: {c1['cell']} {c1['color']}, {c2['cell']} {c2['color']} | "
              f"Move: '{scoreLine}' | P{player} Total: {currentPlayerScore} | Scoreboard: {matchedScoreImg}")

    # 7. Write <game>_mapare_table_scor.txt
    mappingPath = os.path.join(outputDir, f"{gameId}_mapare_table_scor.txt")
    with open(mappingPath, "w") as f:
        for bName, sName in tableMappings:
            f.write(f"{bName}\t{sName}\n")

    print(f"\nGame {gameId} complete. Final Scores: P1={scoreP1}, P2={scoreP2}")
    print(f"Saved {len(boardFiles)} move files and mapping to '{mappingPath}'\n")


def Main():
    # Parse CLI arguments or use defaults
    boardDir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")
    scoreDir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-scor")
    outputDir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE_DIR, "fisiere_solutie")
    emptyBoardPath = sys.argv[4] if len(sys.argv) > 4 else os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")

    os.makedirs(outputDir, exist_ok=True)

    print("==================================================")
    print("        INGENIOUS AUTOMATIC SCORE SYSTEM         ")
    print("==================================================")
    print(f"Board images:     {boardDir}")
    print(f"Scoreboard pool:  {scoreDir}")
    print(f"Output directory: {outputDir}")
    print(f"Reference board:  {emptyBoardPath}")
    print("==================================================\n")

    # Step 1: Scan and extract scores from all candidate scoreboards
    scorDb = ScanScoreboards(scoreDir)

    # Step 2: Discover and group game images
    boardFiles = [
        f for f in os.listdir(boardDir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png')) and '_' in f
    ]

    # Group by game ID
    games = {}
    for f in boardFiles:
        prefix = f.split('_')[0]
        if prefix.isdigit():
            gid = int(prefix)
            games.setdefault(gid, []).append(f)

    # Sort files inside each game by move number
    for gid in games:
        games[gid].sort(key=lambda x: int(x.split('_')[1].split('.')[0]) if x.split('_')[1].split('.')[0].isdigit() else 0)

    sortedGames = sorted(games.keys())
    print(f"Found {len(sortedGames)} games to process: {sortedGames}\n")

    # Step 3: Run pipeline for each game
    for gid in sortedGames:
        print(f"--- Processing Game {gid} ({len(games[gid])} moves) ---")
        ProcessGame(gid, games[gid], boardDir, outputDir, scorDb, emptyBoardPath)

    print("==================================================")
    print("ALL GAMES PROCESSED SUCCESSFULLY!")
    print(f"Output files generated in '{outputDir}'.")
    print("==================================================")


if __name__ == '__main__':
    Main()
