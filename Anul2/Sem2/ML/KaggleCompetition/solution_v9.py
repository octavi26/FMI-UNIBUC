import json
import numpy as np
from catboost import CatBoostRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def run_ordinal_solution():
    print("Loading 66D merged dataset...")
    # Load Patch Features
    with open('data/patch_features.json', 'r') as f:
        p_data = json.load(f)
    # Load 24D Explainable Features
    with open('data/data.json', 'r') as f:
        e_data = json.load(f)
        
    X = np.hstack([np.array(p_data["X_train"]), np.array(e_data["X_train"])])
    Y = np.array(e_data["Y_train"]) # 1.0, 2.0, etc.
    
    X_test = np.hstack([np.array(p_data["X_test"]), np.array(e_data["X_test"])])
    test_ids = e_data["test_ids"]

    X_train, X_val, Y_train, Y_val = train_test_split(
        X, Y, test_size=0.2, random_state=42
    )

    print("Training CatBoost Regressor for Ordinal Classification...")
    # We use a Regressor because the labels are ordered counts
    model = CatBoostRegressor(
        iterations=3000,
        learning_rate=0.04,
        depth=7,
        loss_function='RMSE',
        random_seed=42,
        verbose=100,
        early_stopping_rounds=100
    )

    model.fit(X_train, Y_train, eval_set=(X_val, Y_val))

    print("\nApplying Ordinal Rounding Logic...")
    val_preds_raw = model.predict(X_val)
    # Round to nearest integer and clip to [1, 5]
    val_preds = np.clip(np.round(val_preds_raw), 1, 5).astype(int)
    
    accuracy = accuracy_score(Y_val, val_preds)
    
    print(f"=====================================")
    print(f"ORDINAL REGRESSION ACCURACY: {accuracy * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val, val_preds))

    # Test set predictions
    print("Generating submission...")
    test_preds_raw = model.predict(X_test)
    test_preds = np.clip(np.round(test_preds_raw), 1, 5).astype(int)
    
    with open('submission_v5_ordinal.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, test_preds):
            f.write(f"{img_id},{pred}\n")
    print("Saved submission_v5_ordinal.csv")

if __name__ == "__main__":
    run_ordinal_solution()
