import numpy as np
import matplotlib.pyplot as plt

width = 30
height = 40

ax = plt.gca()
# ax.set_aspect('equal', 'box')
# ax.set_xlim((0,width))
# ax.set_ylim((0,height))

if __name__ == "__main__":
    # d ~ Uniform(0, t/2)
    # alpha ~ Uniform(0, pi/2)
    # Acul atinge o linie <=> d <= l/2 * sin(alpha)
    # Prob = 2l / t * pi
    # Deci pi ~= 2l / tp

    # Draw Lines
    # for i in range(height // t):
    #     y = i * t
    #     plt.plot([0, width], [y, y], linewidth=1, color='black')

    # Draw Pins
    Ys = []
    Xs = [x for x in range(2, 21)]
    for k in range(2, 21):
        t = 2
        raport = 1 / k
        l = raport * t

        sampleSize = 1000000
        ct = 0
        for _ in range(sampleSize):
            alpha = np.random.uniform(0, np.pi / 2)
            x = np.random.uniform(0, width)
            y = np.random.uniform(0, height)
            offsetX = l / 2 * np.sin(alpha)
            offsetY = l / 2 * np.cos(alpha)

            # plt.plot([x - offsetX, x + offsetX], [y - offsetY, y + offsetY], linewidth=1, color='red', alpha=0.2)

            for i in range(height // t):
                yLine = i * t
                if y - offsetY < yLine < y + offsetY:
                    ct += 1

        p = ct / sampleSize
        pi = 2 * l / 2 / p
        error = abs(pi - np.pi)
        Ys.append(error)

    print(Ys)
    plt.plot(Xs, Ys)
    plt.show()
    plt.show()
    pass