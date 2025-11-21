import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()

def BEV(w):
    return (cargoSum+w)**(1-p) * w**p

if __name__ == "__main__":
    sampleSize = 1000
    sumAside = 3000
    cargoSum = 10000
    p = 1/20

    lastPoint = (1000, 1000 + cargoSum - BEV(1000))
    for w in range(2000, 101000, 1000):
        newPoint = (w, w + cargoSum - BEV(w))
        plt.plot([lastPoint[0], newPoint[0]], [lastPoint[1], newPoint[1]], linewidth=2, color='r')

        lastPoint = newPoint

    plt.show()


