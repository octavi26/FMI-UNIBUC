import json
import numpy as np

def merge_datasets():
    print("Loading data.json (new features)...")
    with open('data/data.json', 'r') as f:
        new_data = json.load(f)
        
    print("Loading data_old.json (old features)...")
    with open('data/data_old.json', 'r') as f:
        old_data = json.load(f)
        
    # Check alignment
    if len(new_data['X_train']) != len(old_data['X_train']):
        print(f"Error: Train set size mismatch! {len(new_data['X_train'])} vs {len(old_data['X_train'])}")
        return

    # Merge X_train
    X_train_merged = []
    for i in range(len(new_data['X_train'])):
        X_train_merged.append(new_data['X_train'][i] + old_data['X_train'][i])
        
    # Merge X_test
    X_test_merged = []
    for i in range(len(new_data['X_test'])):
        X_test_merged.append(new_data['X_test'][i] + old_data['X_test'][i])
        
    merged_data = {
        "X_train": X_train_merged,
        "Y_train": new_data['Y_train'], 
        "X_test": X_test_merged,
        "test_ids": new_data['test_ids']
    }
    
    print(f"Merged Feature Vector Size: {len(X_train_merged[0])} (7 new + 4 old)")
    
    # Save as the primary data file
    with open('data/data.json', 'w') as f:
        json.dump(merged_data, f)
        
    print("Successfully merged datasets and updated data.json")

if __name__ == "__main__":
    merge_datasets()
