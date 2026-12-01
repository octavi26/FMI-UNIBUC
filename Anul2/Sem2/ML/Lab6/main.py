import numpy as np
from sklearn.utils import shuffle
import matplotlib.pyplot as plt

def compute_y(x, W, bias):
    # dreapta de decizie
    # [x, y] * [W[0], W[1]] + b = 0
    return (-x * W[0] - bias) / (W[1] + 1e-10)

def plot_decision_boundary(X, y , W, b, current_x, current_y):
    x1 = -0.5
    y1 = compute_y(x1, W, b)
    x2 = 0.5
    y2 = compute_y(x2, W, b)
    # sterge continutul ferestrei
    plt.clf()
    # ploteaza multimea de antrenare
    color = 'r'
    if(current_y == -1):
        color = 'b'
    plt.ylim((-1, 2))
    plt.xlim((-1, 2))
    plt.plot(X[y == -1, 0], X[y == -1, 1], 'b+')
    plt.plot(X[y == 1, 0], X[y == 1, 1], 'r+')
    # ploteaza exemplul curent
    plt.plot(current_x[0], current_x[1], color+'s')
    # afisarea dreptei de decizie
    plt.plot([x1, x2] ,[y1, y2], 'black')
    plt.show(block=False)
    plt.pause(0.3)


def Widrow_Hoff(X, y, E=70, lr=0.1):
    n = len(X[0])
    W = np.zeros(n)
    b = 0
    for e in range(E):
        X, y = shuffle(X, y)
        for t in range(len(X)):
            y_hat = X[t] * W + b
            loss = (y_hat - y[t]) ** 2 / 2
            W = W - lr * (y_hat - y[t]) * X[t]
            b = b - lr * (y_hat - y[t])

def initialize_weights(num_hidden_neurons=5, miu=0, sigma=1):
    W_1 = np.random.normal(size=(2, num_hidden_neurons), loc=miu, scale=sigma)
    b_1 = np.zeros(num_hidden_neurons)
    W_2 = np.random.normal(size=(num_hidden_neurons, 1), loc=miu, scale=sigma)
    b_2 = np.zeros(1)
    return W_1, b_1, W_2, b_2

def forward(X, W_1, b_1, W_2, b_2):
    z_1 = X * W_1 + b_1
    a_1 = np.tanh(z_1)
    z_2 = a_1 * W_2 + b_2
    a_2 = np.sigmoid(z_2)
    return z_1, a_1, z_2, a_2

'''
z_1, a_1, z_2, a_2 = forward(X, W_1, b_1, W_2, b_2)
loss = (-y .* log(a_2) - (1 - y) .* log(1 - a_2)).mean()
accuracy = (round(a_2) == y).mean()
'''

def backward(a_1, a_2, z_1, W_2, X, y, num_samples):
    # al doilea strat
    dz_2 = a_2 - y
    dw_2 = (a_1.T * dz_2) / num_samples
    db_2 = sum(dz_2) / num_samples

    # primul strat
    da_1 = dz_2 * W_2.T
    dz_1 = da_1 * np.tanh_derivative(z_1)
    dw_1 = X.T * dz_1 / num_samples
    db_1 = sum(dz_1) / num_samples

    return dw_1, db_1, dw_2, db_2

'''
W_1 -= lr * dw_1
b_1 -= lr * db_1
W_2 -= lr * dw_2
b_2 -= lr * db_2
'''


def NeuralNetwork(X, y, E=70, lr=0.5, num_hidden_neurons=5):
    X = np.array(X)
    y = np.array(y)

    # FIX: Uncomment this line!
    y = y.reshape(-1, 1)

    W_1, b_1, W_2, b_2 = initialize_weights(num_hidden_neurons)
    for e in range(E):
        X, y = shuffle(X, y)

        z_1, a_1, z_2, a_2 = forward(X, W_1, b_1, W_2, b_2)
        loss = (-y * np.log(a_2) - (1 - y) * np.log(1 - a_2)).mean()
        accuracy = (np.round(a_2) == y).mean()

        dw_1, db_1, dw_2, db_2 = backward(a_1, a_2, z_1, W_2, X, y, num_samples=len(X))
        W_1 -= lr * dw_1
        b_1 -= lr * db_1
        W_2 -= lr * dw_2
        b_2 -= lr * db_2

    _, _, _, predictions = forward(X, W_1, b_1, W_2, b_2)
    return np.sum(np.round(predictions) == y) / len(y)

if __name__ == '__main__':
    # Ex 1
    # d: y = -x + .5
    X = [[0, 0], [0, 1], [1, 0], [1, 1]]
    y = [-1, 1, 1, 1]