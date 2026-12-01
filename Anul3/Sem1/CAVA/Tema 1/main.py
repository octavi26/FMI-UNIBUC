import os
import sys
import cv2

# Add module directories to sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from alignment import extrage_careu
from board.board_graph import LoadBoard
from game.board_diff import GetBoardDiff
from game.game import COLOR_ORDER, Step
from score.detector import ExtractScores


def ScanScoreboards(scoreDir):
    files = sorted([
        f for f in os.listdir(scoreDir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ])

    print(f"Scanning {len(files)} candidate scoreboard images in '{scoreDir}'...")
    results = {}
    for f in files:
        img = cv2.imread(os.path.join(scoreDir, f))
        warped = extrage_careu(img, 500, 1200)
        sc, _ = ExtractScores(warped)
        results[f] = sc

    return results


def FindBestScoreboardMatch(targetScore, scorDb, usedSet):
    # Exact match among unused candidates
    exactUnused = [name for name, sc in scorDb.items() if sc == targetScore and name not in usedSet]
    if exactUnused:
        return exactUnused[0]

    # Exact match among any candidate
    exactAny = [name for name, sc in scorDb.items() if sc == targetScore]
    if exactAny:
        return exactAny[0]

    # Minimum L1 distance match as fallback
    def L1Dist(candidateName):
        sc = scorDb[candidateName]
        return sum(abs(sc[i] - targetScore[i]) for i in range(6))

    candidates = [f for f in scorDb.keys() if f not in usedSet]
    if not candidates:
        candidates = list(scorDb.keys())

    return min(candidates, key=L1Dist)


def ProcessGame(gameId, boardFiles, boardDir, outputDir, scorDb, emptyBoardPath):
    grid = LoadBoard()
    scoreP1 = [0, 0, 0, 0, 0, 0]
    scoreP2 = [0, 0, 0, 0, 0, 0]
    prevImg = cv2.imread(emptyBoardPath)

    usedScoreboards = set()
    tableMappings = []

    for idx, boardFilename in enumerate(boardFiles, start=1):
        currBoardPath = os.path.join(boardDir, boardFilename)
        currImg = cv2.imread(currBoardPath)

        changes = GetBoardDiff(prevImg, currImg)

        # Update board & cumulative score for the active player
        if idx % 2 == 1:
            player = 1
            prevScore = list(scoreP1)
            grid, scoreP1 = Step(grid, scoreP1, changes)
            currentPlayerScore = list(scoreP1)
        else:
            player = 2
            prevScore = list(scoreP2)
            grid, scoreP2 = Step(grid, scoreP2, changes)
            currentPlayerScore = list(scoreP2)

        scoreTokens = [f"{currentPlayerScore[i] - prevScore[i]}{COLOR_ORDER[i]}" for i in range(6) if currentPlayerScore[i] > prevScore[i]]
        scoreLine = " ".join(scoreTokens) if scoreTokens else "-"

        moveName, _ = os.path.splitext(boardFilename)
        outTxtPath = os.path.join(outputDir, f"{moveName}.txt")

        c1, c2 = changes[0], changes[1]
        with open(outTxtPath, "w") as f:
            f.write(f"{c1['cell']} {c1['color']}\n")
            f.write(f"{c2['cell']} {c2['color']}\n")
            f.write(f"{scoreLine}\n")

        matchedScoreImg = FindBestScoreboardMatch(currentPlayerScore, scorDb, usedScoreboards)
        usedScoreboards.add(matchedScoreImg)
        tableMappings.append((boardFilename, matchedScoreImg))

        prevImg = currImg

        print(f"[{boardFilename}] Domino: {c1['cell']} {c1['color']}, {c2['cell']} {c2['color']} | "
              f"Move: '{scoreLine}' | P{player} Total: {currentPlayerScore} | Scoreboard: {matchedScoreImg}")

    mappingPath = os.path.join(outputDir, f"{gameId}_mapare_table_scor.txt")
    with open(mappingPath, "w") as f:
        for bName, sName in tableMappings:
            f.write(f"{bName}\t{sName}\n")

    print(f"\nGame {gameId} complete. Final Scores: P1={scoreP1}, P2={scoreP2}")


if __name__ == '__main__':
    boardDir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE_DIR, "data", "antrenare", "table-joc")
    scoreDir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE_DIR, "data", "antrenare", "table-scor")
    outputDir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(BASE_DIR, "fisiere_solutie")
    emptyBoardPath = sys.argv[4] if len(sys.argv) > 4 else os.path.join(BASE_DIR, "data", "imagini_auxiliare", "tabla_joc_1.jpg")

    os.makedirs(outputDir, exist_ok=True)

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
            gameId = int(prefix)
            games.setdefault(gameId, []).append(f)

    # Sort files inside each game by move number
    for gameId in games:
        games[gameId].sort(key=lambda x: int(x.split('_')[1].split('.')[0]) if x.split('_')[1].split('.')[0].isdigit() else 0)
    sortedGames = sorted(games.keys())

    # Step 3: Run pipeline for each game
    for gameId in sortedGames:
        print(f"--- Processing Game {gameId} ({len(games[gameId])} moves) ---")
        ProcessGame(gameId, games[gameId], boardDir, outputDir, scorDb, emptyBoardPath)
