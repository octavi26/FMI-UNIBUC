import json

def merge_final_dataset():
    print("Loading data.json (17 features)...")
    with open('data/data.json', 'r') as f:
        data = json.load(f)
        
    print("Loading flux features (4 features)...")
    with open('data/flux_features.json', 'r') as f:
        flux = json.load(f)
        
    # Merge X_train
    X_train_merged = []
    for i in range(len(data['X_train'])):
        X_train_merged.append(data['X_train'][i] + flux['X_train'][i])
        
    # Merge X_test
    X_test_merged = []
    for i in range(len(data['X_test'])):
        X_test_merged.append(data['X_test'][i] + flux['X_test'][i])
        
    merged_data = {
        "X_train": X_train_merged,
        "Y_train": data['Y_train'],
        "X_test": X_test_merged,
        "test_ids": data['test_ids']
    }
    
    print(f"Final Merged Feature Vector Size: {len(X_train_merged[0])} dimensions.")
    
    with open('data/data.json', 'w') as f:
        json.dump(merged_data, f)
        
    print("Successfully updated data.json with 21 dimensions.")

if __name__ == "__main__":
    merge_final_dataset()
