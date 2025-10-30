import numpy as np
import matplotlib.pyplot as plt
plt.style.use('dark_background')
ax = plt.gca()

def BEV(alpha, w, X, prob):
    E = 1
    for i in range(len(X)):
        E *= (1 - alpha) * w + X[i]

    return E**(prob)

if __name__ == "__main__":
    X = [1, 2, 6, 22, 200, 1000000]
    XProb = 1/6

    lastPoint = [0, 100]
    for w in range(10, 100000, 10):
        st, dr = 0, 1
        alpha = 1/2
        sampleSize = 100
        for i in range(sampleSize):
            alpha = (st + dr) / 2
            E = BEV(alpha, w, X, XProb)
            if E > w:
                st = alpha
            else:
                dr = alpha
        print(alpha)
        newPoint = [w, alpha * 100]
        plt.plot( [lastPoint[0], newPoint[0]], [lastPoint[1], newPoint[1]], linewidth=2, color='y' )
        lastPoint = newPoint

    plt.show()