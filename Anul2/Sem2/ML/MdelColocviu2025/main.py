import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import Ridge

def NB():
    # BoW
    S = set()
    for x in train_data + test_data:
        S = S | set(x)
    D = {}
    for x in S:
        D[x] = 0

    for i in range(len(train_data)):
        sentence = train_data[i]
        d = dict.copy(D)
        for letter in sentence:
            d[letter] += 1
        train_data[i] = [x[1] for x in d.items()]

    for i in range(len(test_data)):
        sentence = test_data[i]
        d = dict.copy(D)
        for letter in sentence:
            d[letter] += 1
        test_data[i] = [x[1] for x in d.items()]

    n = len(train_data)
    split = int(1 / 5 * n)
    model = MultinomialNB()
    model.fit(train_data[split:], labels[split:])
    # prediction = model.predict(train_data[:split])
    score = model.score(train_data[:split], labels[:split])
    print(score)

def count_f(document, filters, t=0.9):
    doc_np = np.array(document)
    if len(doc_np) < 3:
        return np.zeros(len(filters))

    windows = np.lib.stride_tricks.sliding_window_view(doc_np, 3)

    w_norms = np.linalg.norm(windows, axis=1)
    f_norms = np.linalg.norm(filters, axis=1)
    w_norms[w_norms == 0] = 1.0
    f_norms[f_norms == 0] = 1.0
    dot_products = np.dot(windows, filters.T)
    similarity = dot_products / (w_norms[:, np.newaxis] * f_norms)

    return np.sum(similarity > t, axis=0)

from sklearn.kernel_ridge import KernelRidge
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score

def kernel_ridge_score(train_features, train_labels, test_features, test_labels):
    model = KernelRidge(kernel='linear')
    model.fit(train_features, train_labels)
    return model.score(test_features, test_labels)

def svm_hellinger_score(train_features, train_labels, test_features, test_labels):
    def hellinger_kernel(X1, X2):
        X1_n = X1 / (np.sum(X1, axis=1, keepdims=True) + 1e-10)
        X2_n = X2 / (np.sum(X2, axis=1, keepdims=True) + 1e-10)
        return np.dot(np.sqrt(X1_n), np.sqrt(X2_n).T)

    K_train = hellinger_kernel(train_features, train_features)
    K_test = hellinger_kernel(test_features, train_features)

    model = SVC(kernel='precomputed')
    model.fit(K_train, train_labels)
    return model.score(K_test, test_labels)

if __name__ == '__main__':
    with open("train_sentences.txt", "r", encoding='utf-8') as f:
        train_data = [x[:-1] for x in f.readlines()]
    with open("test_sentences.txt", "r", encoding='utf-8') as f:
        test_data = [x[:-1] for x in f.readlines()]
    with open("words.txt", "r", encoding='utf-8') as f:
        words = [x[:-1] for x in f.readlines()]
    labels = np.load("train_labels.npy").astype(int)

    # NB()

    mapping = {}
    with open("mapping.txt", "r", encoding='utf-8') as f:
        for line in f.readlines():
            mapping[line[0]] = int(line[2:])

    for i in range(len(train_data)):
        sentence = train_data[i]
        features = []
        for letter in sentence:
            try:
                letter = letter.lower()
            except:
                pass
            features.append(0 if letter not in mapping else mapping[letter])
        train_data[i] = features
    for i in range(len(test_data)):
        sentence = test_data[i]
        features = []
        for letter in sentence:
            try:
                letter = letter.lower()
            except:
                pass
            features.append(0 if letter not in mapping else mapping[letter])
        test_data[i] = features
    for i in range(len(words)):
        sentence = words[i]
        features = []
        for letter in sentence:
            try:
                letter = letter.lower()
            except:
                pass
            features.append(0 if letter not in mapping else mapping[letter])
        words[i] = features

    words_np = np.array(words)
    train_features = np.array([count_f(doc, words_np) for doc in train_data])
    test_features = np.array([count_f(doc, words_np) for doc in test_data])

    # Validation Split to show scores
    n = len(train_features)
    split = int(0.8 * n)
    X_train, X_val = train_features[:split], train_features[split:]
    y_train, y_val = labels[:split], labels[split:]

    print("Exercise 3 Score (Kernel Ridge):", kernel_ridge_score(X_train, y_train, X_val, y_val))
    print("Exercise 4 Score (SVM Hellinger):", svm_hellinger_score(X_train, y_train, X_val, y_val))

