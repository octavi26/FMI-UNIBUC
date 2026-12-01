# Ingenious CV - Quick Cheat Sheet (For You)

A practical, no-nonsense guide to the project so you don't get lost in the code, know how everything connects, and can confidently answer the professor.

---

## 1. The Big Picture (How it runs in 3 steps)

When you run `python main.py`:
1. **Find the Domino (`game/board_diff.py`)**:
   - Takes previous board image and current board image.
   - Computes pixel difference (`absdiff`) at all 85 cell centers.
   - Finds the cell with the biggest change + its highest-change adjacent neighbour (must be adjacent because it's a domino).
   - Identifies colors (`R, G, O, B, Y, P`) via HSV median color ranges.
2. **Calculate Move Score & Update State (`game/game.py`)**:
   - For each placed tile, casts rays in all 6 directions on the hexagonal grid.
   - Counts consecutive matching colors to compute points.
   - Alternates players: **Odd moves (1, 3, 5...) = Player 1**, **Even moves (2, 4, 6...) = Player 2**.
3. **Match the Scoreboard (`main.py` + `score/detector.py`)**:
   - Opens all 200 scoreboard pictures in `table-scor/` upfront in parallel (to finish in 10 seconds instead of 2 minutes) and saves their scores in a dictionary.
   - For each move, matches the active player's score `[R, G, O, B, Y, P]` to the scoreboard image with those exact numbers.
4. **Saves Output**:
   - `<game>_<move:02d>.txt` (domino positions, colors, points gained).
   - `<game>_mapare_table_scor.txt` (which scoreboard belongs to which move).

---

## 2. File & Folder Map (What does what?)

```text
├── alignment/             # Shared image cropping/warping (Lab 6 extrage_careu)
│   └── utils.py           # One extrage_careu(image, width, height) used by both board & score
│
├── board/                 # Hexagon grid math & board graph
│   ├── config.py          # Math to calculate all 91 cell center coordinates (85 + 6 corners)
│   ├── hex_coordinates.json # Flat dict: {"1": [x,y], ..., "85": [x,y], "R": [x,y], ...}
│   ├── board_cells.json   # Graph: each cell's 6 neighbours [W, NW, NE, E, SE, SW]
│   ├── board_graph.py     # Loader utility: loads board_cells.json for lookup
│   ├── utils_viz.py       # Helper: draws grid & cell numbers on the image
│   └── main.py            # Quick test: visualizes warped board with cell overlay
│
├── score/                 # Scoreboard peg detection
│   ├── detector.py        # Locates peg peak in each of the 6 columns (R, G, O, B, Y, P) -> 0..18
│   ├── utils_viz.py       # Helper: draws detected pegs & scores on scoreboard
│   └── main.py            # Quick test: visualizes detected pegs on any scoreboard image
│
├── game/                  # Move detection & game rules
│   ├── board_diff.py      # Compares 2 warped boards -> outputs (cell1, color1), (cell2, color2)
│   ├── game.py            # Game logic: 6-direction ray casting & running player scores
│   └── main.py            # Terminal test: step through a single game move-by-move
│
├── precalculations.py     # Generates hex coordinates JSON from scratch & verifies graph
├── main.py                # End-to-end runner (processes games, writes solution files)
└── validation.py          # Official evaluator (grades solution vs ground truth -> 100%)
```

---

## 3. Quick Commands to Know

### A. Run Training & Check Your Grade:
```bash
# 1. Run full pipeline on training data:
python main.py

# 2. Grade your solution (outputs 100% / 8.00 pts):
python validation.py
```

### B. Run on New / Test Data (When professor gives it):
```bash
python main.py <path_table_joc> <path_table_scor> <output_folder>

# Example (Fake Test):
python main.py data/evaluare/fake_test/table-joc data/evaluare/fake_test/table-scor fisiere_solutie_fake
python validation.py fisiere_solutie_fake data/evaluare/fisiere_solutie/fake-test-ground-truth
```

### C. Cool Visual Demos (To show the professor live):
```bash
# 1. Show warped board with hexagon numbers:
python board/main.py data/antrenare/table-joc/1_01.jpg

# 2. Show scoreboard peg detection:
python score/main.py data/antrenare/table-scor/0182.jpg

# 3. Show domino detected between move 1 and move 2:
python game/board_diff.py data/antrenare/table-joc/1_01.jpg data/antrenare/table-joc/1_02.jpg
```

### D. Precalculate Everything from Scratch:
```bash
python precalculations.py
```
*(Runs `save_coords()` to generate `board/hex_coordinates.json` and verifies the board graph)*.

---

## 4. Cheat Sheet for Professor Questions (Q&A)

- **"How do you warp/align the images?"**
  > *"I reused `extrage_careu` from **Laborator 6** in `alignment/utils.py` for both the board and scoreboard — same corner extraction and `cv2.warpPerspective`, just taking width and height as arguments (1000x1000 for board, 500x1200 for scoreboard)."*

- **"How do you know which domino was placed?"**
  > *"I compute `cv2.absdiff` between consecutive aligned board images. I sample the median difference at each of the 85 cell centers. The cell with maximum difference is half of the domino. Then I inspect its adjacent neighbours in the graph (`board_cells.json`) to find the second half. Colors are classified via HSV ranges."*

- **"How does scoring work?"**
  > *"From each of the 2 placed tiles, I step outward in 6 directions (`[W, NW, NE, E, SE, SW]`). I count contiguous cells with the same color until an empty or different-colored cell is met. The newly placed tiles don't score each other."*

- **"How do you map the scoreboards to moves?"**
  > *"The game alternates between 2 players (Player 1 on odd turns, Player 2 on even turns). I maintain the exact running score vector `[R, G, O, B, Y, P]` for both players. Then I match the active player's score vector against the pegs detected in the candidate scoreboard pool."*
