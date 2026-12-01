import numpy as np
import matplotlib.pyplot as plt

def f(t):
    return np.sin(2 * t) + 0.3 * np.cos(10 * t) + 0.05 * np.sin(100 * t)

# Ex1
def Norm(n = 1, expected_val=0, sigma_sqr=1):
    num_sim = n // 2

    U1 = np.random.random(num_sim)
    U2 = np.random.random(num_sim)
    X = np.sqrt(-2 * np.log(U1)) * np.cos(2 * np.pi * U2)
    Y = np.sqrt(-2 * np.log(U1)) * np.sin(2 * np.pi * U2)
    L = list(np.sqrt(sigma_sqr) * X + expected_val) + list(np.sqrt(sigma_sqr) * Y + expected_val)
    # plt.hist(L, bins=50, density=True)
    #
    # x = np.linspace(min(L), max(L), num_sim)
    # y = 1 / np.sqrt(2 * np.pi * sigma_sqr) * np.exp(-(x - expected_val) ** 2 / 2 / sigma_sqr)
    # plt.plot(x, y, linewidth=2)

    return L

def conv(t, sigma = 0.05):
    # F(t) = int(-inf, inf) | f(t - s) * 1 / sqrt(2pi * sigma_sqr) * e ^ (-s^2 / 2sigma_sqr) ds
    # Simulez X1, X2, ... Xn ~i.i.d.~ N(0, sigma_sqr)
    # SnBar = ( f(t - X1) + f(t - X2) + ... + f(t - Xn) ) / n
    # SnBar =P=> |E[f(t - X1)] = F(t)
    # return E[SnBar]

    # Simulam X1 ... Xn
    n = 2000
    X = Norm(n, 0, sigma ** 2)
    SnBar = 0
    for x in X:
        SnBar += f(t - x)
    SnBar /= n
    return SnBar


if __name__ == '__main__':
    x = np.linspace(0, 4, 1000)
    y = f(x)
    plt.plot(x, y)

    x = np.linspace(0, 4, 1000)
    y = conv(x, 0.025)
    plt.plot(x, y, linewidth = 2)

    plt.show()