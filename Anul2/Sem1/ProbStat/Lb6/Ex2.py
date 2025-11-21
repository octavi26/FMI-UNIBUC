from random import sample

import numpy as np

def _E(X):
    ret = 0
    for i in range(len(X)):
        ret += X[i] / len(X)
    return ret

def _BEV(X):
    ret = 1
    for i in range(len(X)):
        ret *= X[i]**(1 / len(X))
    return ret

def BEV(alpha, w, X):
    E = 1
    for i in range(len(X)):
        E *= (1 - alpha) * w + alpha * X[i]

    return E**(1 / len(X))

def _VAR(v):
    E2X = _E(v)**2
    EX2 = _E([x**2 for x in v])
    return EX2 - E2X

if __name__ == '__main__':
    X = [0.5, 1.05, 1.05, 1.05, 1.05, 1.5]
    print("E = " + str(_E(X)))
    print("BEV = " + str(_BEV(X)))

    sampleSize = 1000
    tosses = 300
    startSum = 10
    ret = []
    P = [int(x) for x in 6 * np.random.random(sampleSize * tosses)]
    for i in range(sampleSize):
        Sum = startSum
        for j in range(tosses):
            Sum *= X[P[i * tosses + j]]
        ret.append(Sum - startSum)
    print("Castig = " + str(sum(ret) / sampleSize))
    print("Variatia = " + str(_VAR(ret)))

    ret = []
    P = [int(x) for x in 6 * np.random.random(sampleSize * tosses)]
    for i in range(sampleSize):
        Sum = startSum
        for j in range(tosses):
            Sum = 60/100 * Sum + 40/100 * Sum * X[P[i * tosses + j]]
        ret.append(Sum - startSum)
    print("Castig(40%) = " + str(sum(ret) / sampleSize))
    print("Variatia = " + str(_VAR(ret)))

    Sum = 1
    st, dr = 0, 1
    alpha = 1 / 2
    for i in range(sampleSize):
        alpha = (st + dr) / 2
        E = BEV(alpha, Sum, X)
        if E > Sum:
            st = alpha
        else:
            dr = alpha
    print("Kelly Point = " + str(alpha))


