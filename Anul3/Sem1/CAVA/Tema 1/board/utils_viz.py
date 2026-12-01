import cv2
import matplotlib.pyplot as plt

STAR_COLORS = {
    "R": "#e60000",
    "G": "#009900",
    "P": "#9900cc",
    "B": "#0066ff",
    "Y": "#e6b800",
    "O": "#ff6600",
}


def show_board_grid(warped_img, coords, star_coords=None, title="Ingenious Board"):
    rgb = cv2.cvtColor(warped_img, cv2.COLOR_BGR2RGB)

    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(rgb)
    ax.set_title(title, fontsize=14, fontweight="bold")

    # Support single flat dictionary or separate (hex_coords, star_coords)
    flat_coords = coords if star_coords is None else {**coords, **star_coords}

    for key, (x, y) in flat_coords.items():
        k_str = str(key)
        clean_star_key = k_str.replace("STAR_", "")

        if clean_star_key in STAR_COLORS:
            # Highlight corner stars
            col = STAR_COLORS[clean_star_key]
            ax.plot(x, y, marker="o", markersize=24, color=col, alpha=0.35)
            ax.plot(x, y, marker="*", markersize=14, color=col, markeredgecolor="black")
            offset_y = -18 if y < 500 else 18
            va = "bottom" if y < 500 else "top"
            ax.text(
                x, y + offset_y, clean_star_key,
                color="white", fontsize=8, fontweight="bold", ha="center", va=va,
                bbox=dict(boxstyle="round,pad=0.2", facecolor=col, edgecolor="black", alpha=0.9),
            )
        else:
            # Number playable hexagons
            ax.plot(x, y, marker="o", markersize=3, color="red")
            ax.text(
                x, y, k_str,
                color="black", fontsize=7, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.12", facecolor="white", edgecolor="red", linewidth=0.6, alpha=0.9),
            )

    ax.set_xlim(0, 1000)
    ax.set_ylim(1000, 0)
    ax.axis("off")
    plt.tight_layout()
    plt.show()
