import numpy as np
import matplotlib.pyplot as plt
import time as tmp

plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')
ax.set_xlim((0,1))
ax.set_ylim((0,1))

if __name__ == "__main__":
    sampleSize = 10000
    ct = 0
    for i in range(sampleSize):
        N = 23
        L = [int(x * 365 + 1) for x in np.random.random(N)]
        ct += ( len([x for x in L if L.count(x) >= 2]) / N )
    print("N = 23; P = " + str(ct / sampleSize))

    ct = 0
    for i in range(sampleSize):
        N = 60
        L = [int(x * 365 + 1) for x in np.random.random(N)]
        ct += ( len([x for x in L if L.count(x) >= 2]) / N )
    print("N = 60; P = " + str(ct / sampleSize))

    ct = 0
    for i in range(sampleSize):
        N = 100
        L = [int(x * 365 + 1) for x in np.random.random(N)]
        ct += ( len([x for x in L if L.count(x) >= 2]) / N )
    print("N = 100; P = " + str(ct / sampleSize))
