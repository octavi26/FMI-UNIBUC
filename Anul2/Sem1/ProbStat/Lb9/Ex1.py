import numpy as np
import matplotlib.pyplot as plt

# Exp(x, lamb)
# F(t) = Int(0, t) { lamb * e^-lamb*x } dx = 1 - e^-lamb*t
# F(x) = u
# 1 - e^-lamb*x = u
# x = -ln(1 - u) / lamb
def Finv(u, lamb):
    return -np.log(1 - u) / lamb

if __name__ == "__main__":
    num_sim = 100000
    lamb = 2
    L = [Finv(u, lamb) for u in np.random.random(num_sim)]
    n = int(max(L))
    plt.hist(L, bins=100, density=True)


    x = np.linspace(0, n, 100)
    y = lamb * np.e**(-lamb * x)
    plt.plot(x, y, linewidth=2)

    plt.show()