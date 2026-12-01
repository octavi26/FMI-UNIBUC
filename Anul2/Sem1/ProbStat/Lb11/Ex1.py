import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm

def a():
    for _ in range(sampleSize):
        Xs = [0]
        Ys = [0]
        p = (2 * (np.random.random(n + 1) < 1 / 2) - 1) * ((np.random.random(n + 1) < 1 / 2))
        for i in range(1, n + 1):
            Xs.append(i)
            Ys.append(Ys[i - 1] + p[i])
        plt.plot(Xs, Ys, linewidth="2", color='b', alpha=0.05)

def b():
    L = []
    for i in range(sampleSize):
        L.append( np.sum((2 * (np.random.random(n) < 1/2) - 1) * (np.random.random(n) < 1 / 2)) )

    plt.hist(L, bins=50, density=True)

    x = np.linspace(min(L), max(L), 300)
    y = 1 / np.sqrt(2 * np.pi * n) * np.exp(-x*x / 2 / n)
    plt.plot(x, y)


if __name__ == '__main__':
    sampleSize = 10000
    n = 100

    # a()
    b()

    plt.show()
