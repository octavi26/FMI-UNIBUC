import numpy as np
import matplotlib.pyplot as plt
import time as tmp

plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')
ax.set_xlim((0,1))
ax.set_ylim((0,1))

if __name__ == "__main__":
    sampleSize = 1000
    lastPozRG = (0, 0)
    lastPozGB = (0, 0)
    lastPozBR = (0, 0)
    for i in range(1, sampleSize):
        n = np.random.random(i)
        red_results = 2 * (n < 1/2) + 5 * (n > 1/2)
        n = np.random.random(i)
        green_results = 3 * (n < 5/6) + 6 * (n > 5/6)
        n = np.random.random(i)
        black_results = 1 * (n < 5/6) + 4 * (n > 5/6)

        # print("Red VS Green: " + str(list(red_results > green_results).count(True)))
        # print("Green VS Black: " + str(list(green_results > black_results).count(True)))
        # print("Black VS Red: " + str(list(black_results > red_results).count(True)))

        newPozRG = (i / sampleSize, list(red_results < green_results).count(True) / i)
        newPozGB = (i / sampleSize, list(green_results < black_results).count(True) / i)
        newPozBR = (i / sampleSize, list(black_results < red_results).count(True) / i)

        plt.plot([lastPozRG[0], newPozRG[0]], [lastPozRG[1], newPozRG[1]], linewidth=0.5, color='r')
        plt.plot([lastPozGB[0], newPozGB[0]], [lastPozGB[1], newPozGB[1]], linewidth=0.5, color='g')
        plt.plot([lastPozBR[0], newPozBR[0]], [lastPozBR[1], newPozBR[1]], linewidth=0.5, color='b')

        lastPozRG = newPozRG
        lastPozGB = newPozGB
        lastPozBR = newPozBR


    zaruri = [[2, 2, 2, 5, 5, 5], [3, 3, 3, 3, 3, 5], [1, 4, 4, 4, 4, 4]]
    ct = 0

    L = np.random.random(sampleSize * 4)
    for i in range(0, len(L), 4):
        A = int(L[i] * 3)
        B = (A + int(L[i + 1] * 2)) % 3
        nA = int(L[i + 2] * 6)
        nB = int(L[i + 3] * 6)
        playerADice = zaruri[A][nA]
        playerBDice = zaruri[B][nB]
        if playerADice > playerBDice:
            ct += 1

    print(ct / sampleSize)

    plt.show()
