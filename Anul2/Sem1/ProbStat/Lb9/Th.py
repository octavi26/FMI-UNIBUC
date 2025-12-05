import numpy as np
import matplotlib.pyplot as plt

# Unif(a, b)
def Finv(u, a, b):
    return (b - a) * u + a

if __name__ == "__main__":
    num_sim = 10000
    a = 0
    b = 2
    L = [Finv(u, a, b) for u in np.random.random(num_sim)]
    plt.hist(L, bins=10, density=True)

    x = np.linspace(a, b, 100)
    y = x * 0 + 1 / b - a
    plt.plot(x, y, linewidth=2)

    plt.show()