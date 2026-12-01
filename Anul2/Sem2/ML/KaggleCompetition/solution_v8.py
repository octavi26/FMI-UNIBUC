import json
import numpy as np
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def run_patch_solution():
    print("Reading patch features (42D)...")
    with open('data/patch_features.json', 'r') as f:
        data = json.load(f)

    X = np.array(data["X_train"])
    Y = np.array(data["Y_train"])
    X_test = np.array(data["X_test"])
    test_ids = data["test_ids"]

    # Combine with our previous 24D features for a "Super-Set"
    print("Loading 24D features to merge...")
    with open('data/data.json', 'r') as f:
        data_24 = json.load(f)
    X_24 = np.array(data_24["X_train"])
    X_test_24 = np.array(data_24["X_test"])
    
    X_merged = np.hstack([X, X_24])
    X_test_merged = np.hstack([X_test, X_test_24])
    
    print(f"Final Merged Feature Size: {X_merged.shape[1]} dimensions.")

    X_train, X_val, Y_train, Y_val = train_test_split(
        X_merged, Y, test_size=0.2, random_state=42
    )

    print(f"Training CatBoost on {len(X_train)} samples...")
    model = CatBoostClassifier(
        iterations=3000,
        learning_rate=0.03,
        depth=7,
        l2_leaf_reg=5,
        loss_function='MultiClass',
        random_seed=42,
        verbose=100,
        early_stopping_rounds=100
    )

    model.fit(X_train, Y_train, eval_set=(X_val, Y_val))

    val_predictions = model.predict(X_val).flatten()
    accuracy = accuracy_score(Y_val, val_predictions)
    
    print(f"=====================================")
    print(f"PATCH + EXPLAINABLE ACCURACY: {accuracy * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val, val_predictions))

    print("Generating submission...")
    test_predictions = model.predict(X_test_merged).flatten()
    with open('submission_v4_patch.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, test_predictions):
            f.write(f"{img_id},{int(pred)}\n")
    print("Saved submission_v4_patch.csv")

if __name__ == "__main__":
    run_patch_solution()
