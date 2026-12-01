import cv2
import matplotlib.pyplot as plt
import matplotlib.patches as patches

COLOR_HEX = ["#ff3333", "#00cc00", "#ff8800", "#0088ff", "#e6b800", "#cc00cc"]
COLOR_NAMES = ["R", "G", "O", "B", "Y", "P"]
COLS_X = [75, 146, 218, 289, 360, 431]


def show_scoreboard(warped_img, scores, peaks, title="Scoreboard"):
    rgb = cv2.cvtColor(warped_img, cv2.COLOR_BGR2RGB)
    fig, ax = plt.subplots(figsize=(6, 12))
    ax.imshow(rgb)

    for ci in range(6):
        cx = COLS_X[ci]
        py = peaks[ci]
        col = COLOR_HEX[ci]
        sc = scores[ci]

        # Draw box and center mark on detected peg
        rect = patches.Rectangle((cx - 16, py - 16), 32, 32, linewidth=2, edgecolor=col, facecolor="none")
        ax.add_patch(rect)
        ax.plot(cx, py, marker="+", markersize=8, color=col)

        # Label badge above or below peg
        offset_y = -22 if py > 120 else 22
        va = "bottom" if py > 120 else "top"
        ax.text(
            cx, py + offset_y, f"{COLOR_NAMES[ci]}:{sc}",
            color="white", fontsize=8, fontweight="bold", ha="center", va=va,
            bbox=dict(boxstyle="round,pad=0.2", facecolor=col, edgecolor="black", alpha=0.9),
        )

    ax.set_title(f"{title} | Score: {scores}", fontsize=12, fontweight="bold")
    ax.axis("off")
    plt.tight_layout()
    plt.show()
