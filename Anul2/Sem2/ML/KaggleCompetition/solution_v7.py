import json
import numpy as np
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def run_raw_solution():
    print("Reading raw projection features (183D)...")
    with open('data/raw_projections.json', 'r') as f:
        data = json.load(f)

    X = np.array(data["X_train"])
    Y = np.array(data["Y_train"])
    X_test = np.array(data["X_test"])
    test_ids = data["test_ids"]

    X_train, X_val, Y_train, Y_val = train_test_split(
        X, Y, test_size=0.15, random_state=42 # Slightly larger train set for high-D data
    )

    print(f"Training CatBoost on {len(X_train)} samples with 183 features...")
    model = CatBoostClassifier(
        iterations=3000,
        learning_rate=0.04,
        depth=6,
        l2_leaf_reg=3,
        loss_function='MultiClass',
        random_seed=42,
        verbose=100,
        early_stopping_rounds=100,
        task_type='CPU'
    )

    model.fit(X_train, Y_train, eval_set=(X_val, Y_val))

    print("\nPredicting on validation set...")
    val_predictions = model.predict(X_val).flatten()
    accuracy = accuracy_score(Y_val, val_predictions)
    
    print(f"=====================================")
    print(f"RAW PROJECTION ACCURACY: {accuracy * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val, val_predictions))

    # Generate submission
    print("Generating submission...")
    test_predictions = model.predict(X_test).flatten()
    with open('submission_v3_raw.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, test_predictions):
            f.write(f"{img_id},{int(pred)}\n")
    print("Saved submission_v3_raw.csv")

if __name__ == "__main__":
    run_raw_solution()
