import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')

def solTeoretica(n):
    print(str(int((n-1) / n * 10000) / 100) + "%")

def solEmpirica(n, k):
    sampleSize = 100000
    ct = 0
    P = np.random.random(2 * sampleSize)
    for i in range(0, 2 * sampleSize, 2):
        if int(P[i] * n) > 0 and P[i + 1] < 1/(n - k - 1):
            ct += 1

    # print(str(int(1 / n * 10000) / 100) + "% VS " +str(int(ct / sampleSize * 10000) / 100) + "%")
    return ct / sampleSize

if __name__ == '__main__':
    n = 100
    k = n - 2
    # solTeoretica(n)

    ax.set_xlim((0, 1))
    ax.set_ylim((0, 1))

    lastPoint = (0, 1/n)
    colors = ['r', 'b']
    index = 0
    for k in range(1, n - 1):
        newPoint = (k / (n-2), solEmpirica(n, k))
        plt.plot([lastPoint[0], newPoint[0]], [lastPoint[1], newPoint[1]], linewidth = 2, color = colors[index])
        lastPoint = newPoint
        index = 1 - index


    plt.show()