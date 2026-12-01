import numpy as np
import matplotlib.pyplot as plt
import pickle
import networkx as nx


def valProp(A, tol, maxIter):
    y = np.random.random(A.shape[0])
    iter = 0
    err = 2

    while err  >tol and iter < maxIter:
        y = y / np.linalg.norm(y)
        z = A @ y
        z = z / np.linalg.norm(z)

        err = np.abs(1 - np.abs(z.T @ y))

        y = z
        iter += 1

    return y

def ex(G):
    eign = np.linalg.eig(G).eigenvalues
    Spec = np.unique([round(x.real * 10000) / 10000 for x in eign])
    print(Spec, "\n")

    print("Complet:", len(Spec) == 2)
    print("Bipartit:", (-1 * Spec[::-1] == Spec).all())
    print("Dimensiunea celei mai mari clici:", int(max(Spec) + 1))

    print("-" * 100)

if __name__ == '__main__':
    A = np.random.rand(6, 6)
    print(valProp(A, 1e-6, 10000))
    print("-" * 50)
    print(*[[float(y.real) for y in x] for x in np.linalg.eig(A).eigenvectors.T], sep="\n")

    print("\n" + "=" * 50 + "\n")

    with open('grafuri.pickle', 'rb') as f:
        x1, x2, x3 = pickle.load(f)

    for G in x1, x2, x3:
        ex(G)

    fig, axes = plt.subplots(nrows=2, ncols=2)

    nx.draw(nx.Graph(x1), with_labels=True, ax = axes[0][0])
    nx.draw(nx.Graph(x2), with_labels=True, ax = axes[0][1])
    nx.draw(nx.Graph(x3), with_labels=True, ax = axes[1][0])
    nx.draw(nx.Graph(), with_labels=True, ax = axes[1][1])
    plt.show()

