import json
import os
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def validate_catboost(X_train, Y_train):
    print("\n--- Starting CatBoost Validation (80/20 Split) ---")
    
    # Split the data
    X_train_split, X_val_split, Y_train_split, Y_val_split = train_test_split(
        X_train, Y_train, test_size=0.2, random_state=42
    )

    # Initialize CatBoostClassifier
    # We use high iterations and a small learning rate for better convergence
    model = CatBoostClassifier(
        iterations=2000,
        learning_rate=0.03,
        depth=6,
        loss_function='MultiClass',
        random_seed=42,
        verbose=100, # Print progress every 100 iterations
        task_type='CPU' # Change to 'GPU' if a GPU is available
    )

    print("Training CatBoost model...")
    model.fit(X_train_split, Y_train_split, eval_set=(X_val_split, Y_val_split), early_stopping_rounds=100)

    print("\nPredicting on validation set...")
    val_predictions = model.predict(X_val_split)
    
    # CatBoost predict returns 2D array, flatten it
    val_predictions = val_predictions.flatten()

    accuracy = accuracy_score(Y_val_split, val_predictions)
    print(f"=====================================")
    print(f"CatBoost Validation Accuracy: {accuracy * 100:.2f}%")
    print(f"=====================================")
    
    print("\nClassification Report:")
    print(classification_report(Y_val_split, val_predictions))
    
    # Feature Importance - This is the 'Explainable' part
    print("\nTop 10 Feature Importance:")
    importance = model.get_feature_importance()
    feature_names = [
        "Lines", "Freq Peaks", "Mean Int", "Max Int", "Var (Contrast)", "Radon Std", "Path Len",
        "Original_1", "Original_2", "Original_3", "Original_4",
        "P_Peaks", "P_Bandwidth", "P_Spacing", "P_TemporalVar", "P_PAPR", "P_AngleStd",
        "Flux_Mean", "Flux_Std", "Flux_Max", "Flux_Freq",
        "Entropy", "Blob Count", "Peak Conc"
    ]
    
    sorted_idx = np.argsort(importance)[::-1]
    for i in range(min(10, len(feature_names))):
        print(f"{feature_names[sorted_idx[i]]}: {importance[sorted_idx[i]]:.2f}")

    return model

def create_submission(model, X_test, test_ids):
    print("\nGenerating submission...")
    predictions = model.predict(X_test).flatten()
    
    with open('submission_v2_catboost.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, predictions):
            f.write(f"{img_id},{int(pred)}\n")
    print("Submission saved to submission_v2_catboost.csv")

if __name__ == "__main__":
    print("Reading 24D features from data.json...")
    with open('data/data.json', 'r') as f:
        data = json.load(f)

    X_train = np.array(data["X_train"])
    Y_train = np.array(data["Y_train"])
    X_test = np.array(data["X_test"])
    test_ids = data["test_ids"]

    # Run validation
    model = validate_catboost(X_train, Y_train)
    
    # Generate submission if accuracy is good
    create_submission(model, X_test, test_ids)
