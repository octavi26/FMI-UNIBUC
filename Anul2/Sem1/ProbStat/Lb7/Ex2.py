import numpy as np
import matplotlib.pyplot as plt

def Function(p):
    s = 0
    for i in range(n):
        s += X[1][i]
        if p <= s:
            return X[0][i]

if __name__ == "__main__":
    n = 10
    P = np.random.random(n)
    s = np.sum(P)
    X = ([i for i in range(1, n + 1)], [p / s for p in P])
    # X = ([1, 2, 3, 4], [1/2, 1/4, 1/8, 1/8])

    L = [Function(x) for x in np.random.random(1000000)]
    bin = [0.5]
    for i in range(1, n + 1):
        bin.append(i + 0.5)
    plt.hist(L, bins=bin, density=True)
    plt.xticks([i for i in range(n + 2)])
    plt.show()