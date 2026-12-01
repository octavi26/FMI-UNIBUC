import json
import numpy as np
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

def run_heatmap_solution():
    print("Loading 256D Heatmap features...")
    with open('data/spectral_bins.json', 'r') as f:
        h_data = json.load(f)
        
    print("Loading 24D Explainable features...")
    with open('data/data.json', 'r') as f:
        e_data = json.load(f)
        
    # Merge 256 Heatmap features + 24 Explainable features = 280 Dimensions
    X = np.hstack([np.array(h_data["X_train"]), np.array(e_data["X_train"])])
    Y = np.array(e_data["Y_train"])
    
    X_test = np.hstack([np.array(h_data["X_test"]), np.array(e_data["X_test"])])
    test_ids = e_data["test_ids"]
    
    print(f"Final Super-Set Feature Size: {X.shape[1]} dimensions.")

    # Split for validation
    X_train, X_val, Y_train, Y_val = train_test_split(X, Y, test_size=0.15, random_state=42)

    print("Training CatBoost on High-Resolution Heatmap...")
    model = CatBoostClassifier(
        iterations=4000,
        learning_rate=0.04,
        depth=7,
        l2_leaf_reg=5,
        loss_function='MultiClass',
        random_seed=42,
        verbose=100,
        early_stopping_rounds=200,
        task_type='CPU'
    )

    model.fit(X_train, Y_train, eval_set=(X_val, Y_val))

    print("\nEvaluating results...")
    val_predictions = model.predict(X_val).flatten()
    accuracy = accuracy_score(Y_val, val_predictions)
    
    print(f"=====================================")
    print(f"HEATMAP + GLOBAL ACCURACY: {accuracy * 100:.2f}%")
    print(f"=====================================")
    print(classification_report(Y_val, val_predictions))

    print("Generating submission...")
    test_predictions = model.predict(X_test).flatten()
    with open('submission_v6_heatmap.csv', 'w') as f:
        f.write("id,label\n")
        for img_id, pred in zip(test_ids, test_predictions):
            f.write(f"{img_id},{int(pred)}\n")
    print("Saved submission_v6_heatmap.csv")

if __name__ == "__main__":
    run_heatmap_solution()
