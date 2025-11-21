import numpy as np
import matplotlib.pyplot as plt

def Bernoulli(p):
    X = np.random.random(num_sim) < p
    plt.hist(X.astype(int), bins=[-0.5, 0.49, 0.51, 1.5], density=True)
    plt.xticks([-1,0,1,2])

def Bin(n, p):
    X = np.sum((np.random.random((num_sim, n)) < p), axis = 1)
    bin = [-0.5]
    for i in range(n):
        bin.append(i + 0.5)
    plt.hist(X.astype(int), bins = bin, density=True)
    # plt.xticks([i for i in range(-1, n + 2)])

def Geom(p):
    mask = (np.random.random(num_sim) < p).astype(int)
    X = (np.random.random(num_sim) < 2).astype(int)
    n = 1
    while(np.sum(1 - mask)):
        n += 1
        X = X + (1 - mask)
        mask = mask | (np.random.random(num_sim) < p)

    bin = [-0.5]
    for i in range(n):
        bin.append(i + 0.5)
    plt.hist(X.astype(int), bins = bin, density=True)
    # plt.xticks([i for i in range(-1, n + 2)])

if __name__ == "__main__":
    n = 100
    p = 1 / 6
    num_sim = 1000000

    # Bernoulli(p)
    # Bin(n, p)
    # Geom(p)

    plt.show()