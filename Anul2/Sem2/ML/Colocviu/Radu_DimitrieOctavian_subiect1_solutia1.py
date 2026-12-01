import numpy as np
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error
from sklearn.neighbors import KNeighborsClassifier
from sklearn.kernel_ridge import KernelRidge
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB, MultinomialNB

def NN(X, y, X_test):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    scaler = StandardScaler()
    X = scaler.fit_transform(X)
    X_test = scaler.transform(X_test)

    model = MLPRegressor(
        hidden_layer_sizes=(128,128,),
        activation='relu',
        solver='adam',
        learning_rate='adaptive',
        learning_rate_init=0.001,
        max_iter=50,
        random_state=13,
        loss='squared_error'
    )

    model.fit(X, y)
    return model.predict(X_test)

def testModel(model, X_train, y_train, X_test=None, y_test=None, *, par=None):
    if X_test is None or y_test is None:
        n = len(X_train)
        split = int(0.8 * n)
        X_test = X_train[split:]
        X_train = X_train[:split]
        y_test = y_train[split:]
        y_train = y_train[:split]

    predictions = model(X_train, y_train, X_test)
    return mean_squared_error(y_pred=predictions, y_true=y_test)

def TF_ISF(train_data, train_labels, test_data):
    min_x, max_x = np.min(train_labels.T[0]), np.max(train_labels.T[0])
    min_y, max_y = np.min(train_labels.T[1]), np.max(train_labels.T[1])

    k = 4
    bins = np.linspace(min_x, max_x, k + 1)
    Xs = np.digitize(train_labels.T[0], bins) - 1
    Xs[Xs == k] = k - 1
    bins = np.linspace(min_y, max_y, k + 1)
    Ys = np.digitize(train_labels.T[1], bins) - 1
    Ys[Ys == k] = k - 1

    A =[ ["", "", "", ""],
         ["", "", "", ""],
         ["", "", "", ""],
         ["", "", "", ""] ]
    for i in range(len(train_data)):
        A[Xs[i]][Ys[i]] += (train_data[i])
    corpus = A[0] + A[1] + A[2] + A[3]

    vectorizer = TfidfVectorizer()
    return vectorizer.fit_transform(train_data), vectorizer.transform(test_data)

if __name__ == "__main__":
    with open("data/train_samples.txt", "r", encoding="UTF-8") as f:
        lines = f.readlines()
        train_data = [x.strip()[1:-1] for x in lines]
    train_labels = np.load("data/train_coordinates.npy").astype("float64")
    with open("data/test_samples.txt", "r", encoding="UTF-8") as f:
        lines = f.readlines()
        test_data = [x.strip()[1:-1] for x in lines]

    train_data = [np.array([ord(y) for y in x]) for x in train_data]
    train_data = np.array([
        np.pad(x.ravel(), (0, max(0, 724 - x.size)))[:724]
        for x in train_data
    ])
    test_data = [np.array([ord(y) for y in x]) for x in test_data]
    test_data = np.array([
        np.pad(x.ravel(), (0, max(0, 724 - x.size)))[:724]
        for x in test_data
    ])

    # predictions = NN(train_data, train_labels, test_data)
    print(testModel(NN, train_data, train_labels, test_data))

    # X = [i for i in range(10)]
    # Y = [testModel(SVM, train_data, train_labels, test_data, test_labels, par=[x]) for x in X]
    # plt.plot(X, Y, marker='o', linestyle='-', color='blue')
    # plt.xlabel("X Values")
    # plt.ylabel("Accuracy Scores")
    # plt.grid(True)
    # plt.show()

    np.save('Radu_DImitrieOctavian_subiect1_solutia1.npy', NN(train_data, train_labels, test_data))
    # np.savetxt('my_array.txt', my_array)