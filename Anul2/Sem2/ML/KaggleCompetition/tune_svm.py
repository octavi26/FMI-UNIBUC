import json
import numpy as np
from sklearn import svm, preprocessing
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score

def tune_svm():
    print("Reading merged data...")
    with open('data/data.json', 'r') as f:
        data = json.load(f)

    X = np.array(data["X_train"])
    Y = np.array(data["Y_train"])

    # 1. Scaling is mandatory for SVM
    scaler = preprocessing.StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 2. Define the grid of parameters to test
    # C: Penalty for misclassification
    # Gamma: Kernel coefficient (how far the influence of a single training example reaches)
    param_grid = {
        'C': [0.1, 1, 10, 100, 1000],
        'gamma': [1, 0.1, 0.01, 0.001, 0.0001],
        'kernel': ['rbf']
    }

    print("Starting Grid Search (this may take a few minutes)...")
    # Using cv=3 for speed during search
    grid = GridSearchCV(svm.SVC(), param_grid, refit=True, verbose=2, cv=3, n_jobs=-1)
    grid.fit(X_scaled, Y)

    print("\n=====================================")
    print("Best Parameters found:", grid.best_params_)
    print(f"Best CV Accuracy: {grid.best_score_ * 100:.2f}%")
    print("=====================================\n")

    # Optional: Verify on a separate validation set
    X_train, X_val, Y_train, Y_val = train_test_split(X_scaled, Y, test_size=0.2, random_state=42)
    best_clf = grid.best_estimator_
    best_clf.fit(X_train, Y_train)
    val_preds = best_clf.predict(X_val)
    print(f"Final Validation Accuracy: {accuracy_score(Y_val, val_preds) * 100:.2f}%")

if __name__ == "__main__":
    tune_svm()
