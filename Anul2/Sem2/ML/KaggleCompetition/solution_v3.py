import json
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def validate_locally(X_train, Y_train):
    print("\n--- Starting Random Forest Validation (80/20 Split) ---")
    X_train_split, X_val_split, Y_train_split, Y_val_split = train_test_split(
        X_train, Y_train, test_size=0.2, random_state=42
    )

    print("Training Random Forest model...")
    # Using 500 trees for robustness
    clf = RandomForestClassifier(n_estimators=500, random_state=42, n_jobs=-1)
    clf.fit(X_train_split, Y_train_split)

    print("Predicting on validation set...")
    val_predictions = clf.predict(X_val_split)

    accuracy = accuracy_score(Y_val_split, val_predictions)
    print(f"=====================================")
    print(f"Local Validation Accuracy: {accuracy * 100:.2f}%")
    print(f"=====================================")
    
    print("\nClassification Report:")
    print(classification_report(Y_val_split, val_predictions))
    
    return accuracy

if __name__ == "__main__":
    print("reading data")
    with open('data/data.json', 'r') as f:
        data = json.load(f)

    X_train = np.array(data["X_train"])
    Y_train = np.array(data["Y_train"])

    validate_locally(X_train, Y_train)
