import json
import os
import numpy as np
from sklearn import svm, preprocessing
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.multiclass import OneVsOneClassifier

def norm_data(x_train, x_test):
    scaler = preprocessing.StandardScaler()
    scaler.fit(x_train)
    scaled_x_train = scaler.transform(x_train)
    scaled_x_test = scaler.transform(x_test)
    return scaled_x_train, scaled_x_test

def validate_locally_ovo(X_train, Y_train):
    print("\n--- Starting One-Vs-One SVM Validation (80/20 Split) ---")
    X_train_split, X_val_split, Y_train_split, Y_val_split = train_test_split(
        X_train, Y_train, test_size=0.2, random_state=42
    )

    print("Normalizing split data...")
    X_train_norm, X_val_norm = norm_data(X_train_split, X_val_split)

    print("Training One-Vs-One SVM model (10 internal classifiers)...")
    # Base estimator updated to: C=100, gamma=0.01
    base_svm = svm.SVC(C=100.0, kernel='rbf', gamma=0.01)
    
    # OneVsOneClassifier explicitly trains a model for each pair of classes
    clf = OneVsOneClassifier(base_svm, n_jobs=-1)
    clf.fit(X_train_norm, Y_train_split)

    print("Predicting on validation set...")
    val_predictions = clf.predict(X_val_norm)

    accuracy = accuracy_score(Y_val_split, val_predictions)
    print(f"=====================================")
    print(f"OvO SVM Validation Accuracy: {accuracy * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val_split, val_predictions))

    return accuracy

if __name__ == "__main__":
    print("reading data")
    with open('data/data.json', 'r') as f:
        data = json.load(f)

    X_train = np.array(data["X_train"])
    Y_train = np.array(data["Y_train"])

    validate_locally_ovo(X_train, Y_train)
