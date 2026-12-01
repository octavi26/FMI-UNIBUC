import numpy as np
import matplotlib.pyplot as plt

def a(n):
    med = 0
    for _ in range(sampleSize):
        snbar = 0
        for _ in range(n):
            snbar += (np.random.exponential(1 / lamb))
        snbar /= n

        med += snbar
    med = med / sampleSize

    print(str(med) +  " vs " + str(1 / lamb) )

def plotDesnity(a, b, miu, sigma_sqr):
    x = np.linspace(a, b, 300)
    y = 1 / np.sqrt(2 * np.pi * sigma_sqr) * np.exp(-(x - miu)**2 / 2 / sigma_sqr)
    plt.plot(x, y, linewidth=2.5)

def b(n):
    L = []
    for _ in range(sampleSize):
        snbar = 0
        for _ in range(n):
            snbar += (np.random.exponential(1 / lamb))
        snbar /= n

        L.append(snbar)

    plt.hist(L, bins = 50, density = True)
    plotDesnity(min(L), max(L), 1 / lamb, 1 / n / lamb / lamb )

if __name__ == '__main__':
    sampleSize = 10000
    lamb  = 2

    a(100)
    b(100)

    plt.show()