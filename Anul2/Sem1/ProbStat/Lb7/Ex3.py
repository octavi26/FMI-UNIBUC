import numpy as np
import matplotlib.pyplot as plt

def Bin(n, p):
    X = 10 + np.sum((np.random.random((num_sim, n)) < p), axis = 1)
    bin = [-0.5]
    for i in range(n):
        bin.append(i + 0.49)
        bin.append(i + 0.51)
    plt.hist(X.astype(int), bins = bin, density=True)
    # plt.xticks([i for i in range(-1, n + 2)])

def Function(p):
    s = 0
    k = 0
    k_fact = 1
    while True:
        s += np.e**(-lamb) * lamb**k / k_fact
        if p <= s:
            return k
        k += 1
        k_fact = k_fact * k

if __name__ == "__main__":
    num_sim = 10000
    lamb = 3

    L = [Function(x) for x in np.random.random(num_sim)]
    n = max(L)
    bin = [-0.5]
    for i in range(n):
        bin.append(i + 0.49)
        bin.append(i + 0.51)
    plt.hist(L, bins = bin, density=True)

    Bin(20, lamb/20)
    plt.show()