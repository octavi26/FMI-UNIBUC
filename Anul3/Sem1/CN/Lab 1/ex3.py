import numpy as np
import matplotlib.pyplot as plt

if __name__ == '__main__':
    # a)
    points = np.genfromtxt('regresie.csv', delimiter=",")

    A = points.copy()
    b = A[:,1].copy()
    A[:,1] = np.ones(A.shape[0])
    print(A, b)

    # b)
    x, _, _, _ = np.linalg.lstsq(A, b)
    print(x)

    # c)
    X = np.array([-2, 1])
    Y = x[0] * X + x[1]
    plt.plot(X, Y)
    for [x, y] in points:
        plt.plot(x, y, marker="x", markersize=8, color="green")

    plt.show()