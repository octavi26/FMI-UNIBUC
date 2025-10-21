import numpy as np
import matplotlib.pyplot as plt
import time as tmp

plt.style.use('dark_background')
ax = plt.gca()
ax.set_aspect('equal', 'box')
ax.set_xlim((0,1))
ax.set_ylim((0,1))

if __name__ == "__main__":
    n = 100000

    startTime = tmp.time()
    lastPoz = (0, 0)
    for i in range(1, n):
        prob = np.sum(np.random.random(i) < 1/2) / i
        newPoz = (i / n, prob)
        plt.plot([lastPoz[0], newPoz[0]], [lastPoz[1], newPoz[1]], linewidth=0.5, color='g')
        lastPoz = newPoz
    endTime = tmp.time()
    print(endTime - startTime)

    startTime = tmp.time()
    lastPoz = (0, 0)
    for i in range(1, n):
        prob = len([x for x in np.random.random(i) if x < 1/2]) / i
        newPoz = (i / n, prob)
        plt.plot([lastPoz[0], newPoz[0]], [lastPoz[1], newPoz[1]], linewidth=0.5, color='g')
        lastPoz = newPoz
    endTime = tmp.time()
    print(endTime - startTime)

    plt.show()
