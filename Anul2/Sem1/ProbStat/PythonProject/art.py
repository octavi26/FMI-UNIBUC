import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')
# ax.set_xlim((-1,1))

if __name__ == "__main__":
    for k in range(1, 2001):
        teta = np.pi / 4
        alpha = np.cos(4 * np.pi * k / 2000 + np.pi / 8)
        beta = np.cos(8 * np.pi * k / 2000 + np.pi / 4)
        x1 = alpha * np.cos(teta) - beta * np.sin(teta)
        y1 = alpha * np.sin(teta) + beta * np.cos(teta)

        teta = np.pi / 4
        alpha = np.sin(6 * np.pi * k / 2000 + 7 * np.pi / 8)
        beta = np.sin(3 * np.pi * k / 2000 + 5 * np.pi / 3)
        x2 = alpha * np.cos(teta) - beta * np.sin(teta)
        y2 = alpha * np.sin(teta) + beta * np.cos(teta)

        plt.plot([x1, x2], [y1, y2], linewidth = 0.5, color = 'w', alpha = 0.2)

    plt.show()
