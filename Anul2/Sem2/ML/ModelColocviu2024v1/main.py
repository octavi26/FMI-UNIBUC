import numpy as np
import matplotlib.pyplot as plt
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.kernel_ridge import KernelRidge
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB, MultinomialNB

def NaiveBayes(X, y, X_test, model_type='gaussian'):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    if model_type == 'gaussian':
        nb = GaussianNB()
    elif model_type == 'multinomial':
        nb = MultinomialNB()

    nb.fit(X, y)
    return nb.predict(X_test)

def KernelFunction_Intersection(X, Y, normalisation=False):
    X = np.array(X)
    Y = np.array(Y)
    K =  np.sum(np.minimum(X[:, np.newaxis, :], Y[np.newaxis, :, :]), axis=2)

    if normalisation:
        K_xx = np.sum(np.minimum(X, X), axis=1)
        K_yy = np.sum(np.minimum(Y, Y), axis=1)
        denominator = np.sqrt(K_xx[:, np.newaxis] * K_yy[np.newaxis, :])

        return np.divide(K, denominator, out=np.zeros_like(K), where=denominator != 0)
    else:
        return K

def KernelFunction_Hellinger(X, Y, normalisation=False):
    X = np.array(X)
    Y = np.array(Y)
    K = np.sqrt(np.maximum(X, 0)) @ np.sqrt(np.maximum(Y, 0)).T

    if normalisation:
        K_xx = np.sum(X, axis=1)
        K_yy = np.sum(Y, axis=1)
        denominator = np.sqrt(K_xx[:, np.newaxis] * K_yy[np.newaxis, :])

        return np.divide(K, denominator, out=np.zeros_like(K), where=denominator != 0)
    else:
        return K

def SVM(X, y, X_test, c = 1.0):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    svm = SVC(kernel='precomputed', C = c)

    svm.fit(X, y)
    return svm.predict(X_test)

def KRR(X, y, X_test, a = 1.0):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    krr = KernelRidge(kernel='precomputed', alpha = a)

    krr.fit(X, y)
    return np.clip(np.round(krr.predict(X_test)), 0, 3)

def KNN(X, y, X_test, n_neighbors=3):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    knn = KNeighborsClassifier(n_neighbors=n_neighbors, metric='manhattan')

    knn.fit(X, y)
    return knn.predict(X_test)

def Adam(X, y, X_test):
    X = np.array(X)
    y = np.array(y)
    X_test = np.array(X_test)

    scaler = StandardScaler()
    X = scaler.fit_transform(X)
    X_test = scaler.transform(X_test)

    model = MLPClassifier(
        hidden_layer_sizes=(100,),
        activation='relu',
        solver='adam',
        learning_rate='adaptive',
        learning_rate_init=0.001,
        max_iter=100,
        random_state=13
    )

    model.fit(X, y)
    return model.predict(X_test)

def testModel(model, X_train, y_train, X_test=None, y_test=None, *, par=None):
    if X_test is None or y_test is None:
        n = len(X_train)
        split = int(0.8 * n)
        X_train, X_test = X_train[:split], X_train[split:]
        y_train, y_test = y_train[:split], y_train[split:]

    if par is None:
        predictions = model(X_train, y_train, X_test)
    else:
        predictions = model(X_train, y_train, X_test, *par)
    return np.sum(predictions == y_test) / len(y_test)

def Markov(data, a, b, k=6):
    data = data.T
    X, Y, Z = data

    def matrix(axis_data, a, b, k=k):
        bins = np.linspace(a, b, k + 1)
        axis_data = np.digitize(axis_data, bins) - 1
        axis_data[axis_data == k] = k - 1

        A = np.zeros((k, k))
        for i in range(1, len(axis_data)):
            A[axis_data[i - 1]][axis_data[i]] += 1

        A = np.array([np.zeros(len(line)) if np.sum(line) == 0 else line / np.sum(line) for line in A])
        return A.ravel()

    return np.concat([matrix(X, a[0], b[0]), matrix(Y, a[1], b[1]), matrix(Z, a[2], b[2])])


from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import accuracy_score


def evaluate_with_kfold(model_class, X, y, k=5, **model_kwargs):
    """
    Evaluates an initialized scikit-learn model using K-Fold Cross Validation.
    """
    X = np.array(X)
    y = np.array(y)

    # Initialize the Stratified K-Fold splitter
    # shuffle=True ensures the data is randomized before splitting
    skf = StratifiedKFold(n_splits=k, shuffle=True, random_state=42)

    accuracies = []

    # skf.split returns the exact indices for the train and validation sets for each fold
    for train_index, val_index in skf.split(X, y):
        # 1. Split the data for this specific fold
        X_train_fold, X_val_fold = X[train_index], X[val_index]
        y_train_fold, y_val_fold = y[train_index], y[val_index]

        # 2. Initialize a fresh model for this fold
        model = model_class(**model_kwargs)

        # 3. Train and predict
        model.fit(X_train_fold, y_train_fold)
        predictions = model.predict(X_val_fold)

        # 4. Calculate accuracy and store it
        fold_acc = accuracy_score(y_val_fold, predictions)
        accuracies.append(fold_acc)

    # Return the mean accuracy across all K folds
    return np.mean(accuracies)

if __name__ == "__main__":
    with open('data/train.txt', 'r') as f:
        lines = [line.strip() for line in f.readlines()[1:]]
        train_data, train_labels = [np.loadtxt("data/data/" + x[:-2], delimiter=',') for x in lines], [int(x[-1:]) for x in lines]
    with open('data/test_labels.txt', 'r') as f:
        lines = [line.strip() for line in f.readlines()[1:]]
        test_data, test_labels = [np.loadtxt("data/data/" + x[:-2], delimiter=',') for x in lines], [int(x[-1:]) for x in lines]


    '''Ex 1'''
    # train_data = np.array([
    #     np.pad(x.ravel(), (0, max(0, 459 - x.size)))[:459]
    #     for x in train_data
    # ])
    # test_data = np.array([
    #     np.pad(x.ravel(), (0, max(0, 459 - x.size)))[:459]
    #     for x in test_data
    # ])
    # print(testModel(Adam, train_data, train_labels, test_data, test_labels))

    '''Ex 2'''
    all_train_data = np.vstack(train_data)
    global_min = np.min(all_train_data, axis=0)
    global_max = np.max(all_train_data, axis=0)
    train_data = [Markov(x, global_min, global_max) for x in train_data]
    test_data = [Markov(x, global_min, global_max) for x in test_data]
    # print(testModel(KNN, train_data, train_labels, test_data, test_labels, par=[1]))

    X = [i + 1 for i in range(10)]
    Y = [testModel(KNN, train_data, train_labels, test_data, test_labels, par=[x]) for x in X]
    plt.plot(X, Y, marker='o', linestyle='-', color='blue')
    plt.xlabel("K Values")
    plt.ylabel("Accuracy Scores")
    plt.grid(True)
    plt.show()

    '''Ex 3'''
    # all_train_data = np.vstack(train_data)
    # global_min = np.min(all_train_data, axis=0)
    # global_max = np.max(all_train_data, axis=0)
    # train_data = [Markov(x, global_min, global_max) for x in train_data]
    # test_data = [Markov(x, global_min, global_max) for x in test_data]
    # print(testModel(SVM, KernelFunction_Intersection(train_data, train_data), train_labels,
    #                 KernelFunction_Intersection(test_data, train_data), test_labels, par=[10]))

    # X = [i for i in range(-2, 5)]
    # Y = [testModel(SVM, KernelFunction_Intersection(train_data, train_data), train_labels,
    #                KernelFunction_Intersection(test_data, train_data), test_labels, par=[10**x]) for x in X]
    # plt.plot(X, Y, marker='o', linestyle='-', color='blue')
    # plt.xlabel("Log(C) Values")
    # plt.ylabel("Accuracy Scores")
    # plt.grid(True)
    # plt.show()