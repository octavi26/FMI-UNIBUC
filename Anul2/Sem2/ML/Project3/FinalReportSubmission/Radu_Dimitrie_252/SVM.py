import json
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

# Used for ploting the graph
def score(X_train, X_test, y_train, y_test, kernel, C):
    model = SVC(kernel=kernel, C=C)
    model.fit(X_train, y_train)
    return model.score(X_test, y_test)

if __name__ == "__main__":
    print("Loading data")
    with open('../data/data.json', 'r') as f:
        data = json.load(f)

    X = np.array(data["X_train"])
    Y = np.array(data["Y_train"])
    X_test = np.array(data["X_test"])
    test_ids = data["test_ids"]

    # Simple scaling for SVM
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_test_scaled = scaler.transform(X_test)

    # SPlitting the set 80/20 for validation
    X_train, X_val, Y_train, Y_val = train_test_split(X_scaled, Y, test_size=0.2)

    # Xs = [10**i for i in range(-1, 4)]
    # Ys_linear, Ys_rbf= [], []
    # print("Evaluating")
    # # for x in Xs:
    # #     print(f"Starting linear C={x}")
    # #     Ys_linear.append(score(X_train, X_val, Y_train, Y_val, kernel="linear", C=x))
    # for x in Xs:
    #     print(f"Starting rbf C={x}")
    #     Ys_rbf.append(score(X_train, X_val, Y_train, Y_val, kernel="rbf", C=x))
    #
    # # plt.plot(Xs, Ys_linear, marker='o', linestyle='-', color='blue', label="Linear")
    # plt.plot(Xs, Ys_rbf, marker='o', linestyle='-', color='red', label="RBF")
    # plt.xlabel("C Values")
    # plt.ylabel("Accuracy Scores")
    # # plt.legend(loc='best')
    # plt.grid(True)
    # plt.show()

    print("Training SVM")
    model = SVC(kernel='rbf', C=1.0)
    model.fit(X_train, Y_train)
    val_predictions = model.predict(X_val)
    accuracy = accuracy_score(Y_val, val_predictions)
    print(f"Validation Accuracy: {accuracy * 100:.2f}%")
    print(classification_report(Y_val, val_predictions))

    test_predictions = model.predict(X_test_scaled)
    with open('submission.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, test_predictions):
            f.write(f"{img_id},{int(pred)}\n")
    print("Saved submission.csv")
