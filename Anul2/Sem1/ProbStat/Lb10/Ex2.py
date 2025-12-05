from dbm import error

import numpy as np
import matplotlib.pyplot as plt

def f1(x):
    return np.sin(x)

def f2(x):
    return np.sin(1 / (x + 0.01))

def f3(x):
    return np.cos(x) * np.exp(-x)

def EstimareIntegrala(f, b=1, alpha = 0.95, error = 10 ** (-2)):
    x = np.linspace(0, b, 500)
    y = f(x)
    Integral = np.trapezoid(y, x)
    if b != 1:
        Integral = 0.5

    n = int((1 / (1 - alpha) / 4 / error ** 2) + 5)
    count = 0
    sampleSize = 1000
    for _ in range(sampleSize):
        U = np.random.random(n) * b
        I_MC = sum(f(U)) / n
        count += (abs(I_MC - Integral) < error)

    print( str(int(count/sampleSize * 10000) / 100) + "% > " + str(alpha * 100) + "%" )
    U = np.random.random(n) * b
    I_MC = sum(f(U)) / n
    print("Integral: " + str(Integral) + "   VS   Simulation: " + str(I_MC))


if __name__ == '__main__':
    error = 10 ** (-2)
    alpha = 0.95

    EstimareIntegrala(f1)
    EstimareIntegrala(f2)
    EstimareIntegrala(f2, 100000)