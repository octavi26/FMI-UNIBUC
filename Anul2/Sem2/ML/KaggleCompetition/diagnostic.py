import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import os

def analyze_errors():
    print("Loading data and model...")
    with open('data/data.json', 'r') as f:
        data = json.load(f)
    X = np.array(data["X_train"])
    Y = np.array(data["Y_train"])

    # Get the real IDs for the training set as a simple numpy array of strings
    df_train = pd.read_csv('data/train.csv')
    train_ids = np.array(df_train['id'].tolist())

    # Ensure lengths match
    if len(X) != len(train_ids):
        print(f"Warning: X and train_ids mismatch! {len(X)} vs {len(train_ids)}")
        # If mismatch, we use the smaller size
        min_size = min(len(X), len(train_ids))
        X = X[:min_size]
        Y = Y[:min_size]
        train_ids = train_ids[:min_size]

    X_train, X_val, Y_train, Y_val, ids_train, ids_val = train_test_split(
        X, Y, train_ids, test_size=0.2, random_state=42
    )

    model = CatBoostClassifier(iterations=1000, learning_rate=0.05, depth=6, verbose=0)
    model.fit(X_train, Y_train)
    
    preds = model.predict(X_val).flatten()
    probs = model.predict_proba(X_val)
    
    # 1. Confusion Matrix
    cm = confusion_matrix(Y_val, preds)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=[1,2,3,4,5])
    disp.plot(cmap='Blues')
    plt.title("Confusion Matrix: Where is it failing?")
    plt.savefig('confusion_matrix.png')
    print("Saved confusion_matrix.png")

    # 2. Find "Confidence" Errors
    errors = []
    for i in range(len(Y_val)):
        if preds[i] != Y_val[i]:
            pred_idx = int(preds[i] - 1)
            errors.append({
                'id': ids_val[i],
                'actual': int(Y_val[i]),
                'pred': int(preds[i]),
                'conf': float(probs[i][pred_idx])
            })
    
    errors_df = pd.DataFrame(errors).sort_values(by='conf', ascending=False)
    print("\nTop 5 Most Confident Errors:")
    print(errors_df.head(5))
    
    # 3. Visualize the "Worst" Errors
    num_errors = min(10, len(errors_df))
    if num_errors > 0:
        fig, axes = plt.subplots(2, 5, figsize=(20, 8))
        axes = axes.flatten()
        for i in range(num_errors):
            row = errors_df.iloc[i]
            img_path = os.path.join('data/train', row['id'])
            img = plt.imread(img_path)
            ax = axes[i]
            ax.imshow(img)
            ax.set_title(f"A:{row['actual']} P:{row['pred']} ({row['conf']:.2f})")
            ax.axis('off')
        
        plt.tight_layout()
        plt.savefig('error_visuals.png')
        print("Saved error_visuals.png")

if __name__ == "__main__":
    analyze_errors()
