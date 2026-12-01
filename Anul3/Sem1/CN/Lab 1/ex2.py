import numpy as np


# a)
def eliminare_gaussiana(A, b):
    n = len(b)

    for k in range(0, n - 1):
        for i in range(k + 1, n):
            A[i][k] = -A[i][k] / A[k][k]

            for j in range(k + 1, n):
                A[i][j] = A[i][j] + A[k][j] * A[i][k]

            b[i] = b[i] + b[k] * A[i][k]

    return np.triu(A), b

# b)
def utris(U, x):
    n = len(x)

    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n):
            x[i] = x[i] - U[i][j] * x[j]
        x[i] = x[i] / U[i][i]

    return x

if __name__ == '__main__':
    # c)
    n = 6
    A = np.random.rand(n, n)
    b = np.random.rand(n)

    A2 = A.copy()
    b2 = b.copy()

    U, b_modificat = eliminare_gaussiana(A, b)
    x = utris(U, b_modificat)

    print(x)

    x2 = np.linalg.solve(A2, b2)
    r = np.linalg.norm(A2 @ x - b2)
    err = np.linalg.norm(x - x2)

    print(x2, r, err)
