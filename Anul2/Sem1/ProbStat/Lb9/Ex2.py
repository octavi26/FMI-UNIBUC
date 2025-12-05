import numpy as np
import matplotlib.pyplot as plt

# Cauchy(x0, lamb)
# F(x) = 1/pi * arctan((x-x0)/lamb) + 1/2
# F(x) = u
# 1/pi * arctan((x-x0)/lamb) + 1/2 = u
# arctan((x-x0)/lamb) = pi*(u - 1/2)
# x = lamb * tan(pi * (u - 1/2)) + x0
def Finv(u, x0, gama):
    return gama * np.tan(np.pi * (u - 1/2)) + x0

if __name__ == "__main__":
    num_sim = 1000000
    x0 = 0
    gama = 1
    L = [Finv(u, x0, gama) for u in np.random.random(num_sim) if -10 <= Finv(u, x0, gama) <= 10]
    m = int(min(L))
    n = int(max(L))
    plt.hist(L, range=[-10, 10], bins=500, density=True)


    x = np.linspace(-10, 10, 300)
    y = 1 / np.pi * np.arctan((x-x0) / gama) + 1 / 2
    df = np.gradient(y, x)
    plt.plot(x, df, linewidth=2)


    L = [Finv(u, x0, gama) for u in np.random.random(num_sim)]
    x = np.linspace(-10000000000, 10000000000, 10000000)
    y = 1 / np.pi * np.arctan((x - x0) / gama) + 1 / 2
    df = np.gradient(y, x)
    print(sum(L) / len(L))

    plt.show()