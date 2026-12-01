from symtable import Function

import numpy as np
import matplotlib.pyplot as plt

# dens = 1 / sqrt(2pi) * e ^ (-s^2 / 2)
# func = int(-inf, x) | dens ds
# func = int(-inf, x) | exp(-s^2 / 2) ds / sqrt(2pi)
# func = TabelZ(x)
# Deci nu putem folosi metoda transformarii inverse . . .

## Transforamre Box-Muller
# Fie X,Y ~i.i.d.~ N(0, 1)
# bell = exp(- (x^2 + y^2) / 2)
# Coordonatele polare ale acestui punct:
# R^2 = x^2 + y^2
# R ~ Exp(1/2)
# theta = arctan2(y, x)
# theta ~ Unif(0, 2pi)

## Practic simulam EXPONENTIAL(1/2) un r^2 si UNIFORM(0,2pi) un theta
# R_patrat = np.random.exponential(1/2)
# theta = np.random.uniform(0, 2 * np.pi)
## OR
# U1, U2 ~ Unif(0, 1)
# R^2 = -ln(U1)
# theta = 2piU2

# Consturiesc X,Y ~i.i.d.~ N(0, 1)
# X = R*cos(theta) = sqrt(2ln(U1))cos(2piU)
# Y = R*sin(theta) = sqrt(2ln(U1))sin(2piU)

def Function(num_sim):
    U1 = np.random.random(num_sim)
    U2 = np.random.random(num_sim)
    X = np.sqrt(-2 * np.log(U1)) * np.cos(2 * np.pi * U2)
    Y = np.sqrt(-2 * np.log(U1)) * np.sin(2 * np.pi * U2)
    return list(X) + list(Y)

def simNormal(expected_val = 0, sigma_sqr = 1):
    num_sim = 4000

    U1 = np.random.random(num_sim)
    U2 = np.random.random(num_sim)
    X = np.sqrt(-2 * np.log(U1)) * np.cos(2 * np.pi * U2)
    Y = np.sqrt(-2 * np.log(U1)) * np.sin(2 * np.pi * U2)
    L =  list(np.sqrt(sigma_sqr) * X + expected_val) + list(np.sqrt(sigma_sqr) * Y + expected_val)
    plt.hist(L, bins=50, density=True)

    x = np.linspace(min(L), max(L), num_sim)
    y = 1 / np.sqrt(2 * np.pi * sigma_sqr) * np.exp(-(x - expected_val) ** 2 / 2 / sigma_sqr)
    plt.plot(x, y, linewidth=2)

    return L

if __name__ == '__main__':
    num_sim = 4000

    simNormal(2, 4)

    plt.show()