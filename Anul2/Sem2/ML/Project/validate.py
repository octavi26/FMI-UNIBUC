import json
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from solution import predict

def validate(json_path):
    print(f"Loading data from {json_path}...")
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    print("Preparing feature matrices...")
    X = np.array([d['features'] for d in data])
    y = np.array([d['label'] for d in data])
    ids = [d['id'] for d in data]
    
    print("Performing stratified split...")
    X_train, X_val, y_train, y_val, ids_train, ids_val = train_test_split(
        X, y, ids, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Starting prediction on {len(X_val)} samples...")
    results = predict(X_train, y_train, X_val, ids_val)
    preds = [r[1] for r in results]
    
    print("\nCalculating metrics...")
    print(f"Accuracy: {accuracy_score(y_val, preds):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_val, preds))

if __name__ == '__main__':
    validate('processed_train.json')
