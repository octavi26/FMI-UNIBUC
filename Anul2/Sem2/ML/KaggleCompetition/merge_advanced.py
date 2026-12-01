import json

def merge_advanced_features():
    print("Loading primary data (21 features)...")
    with open('data/data.json', 'r') as f:
        data = json.load(f)
        
    print("Loading advanced physical features (3 features)...")
    with open('data/advanced_physical_features.json', 'r') as f:
        adv = json.load(f)
        
    # Merge X_train
    X_train_final = []
    for i in range(len(data['X_train'])):
        X_train_final.append(data['X_train'][i] + adv['X_train'][i])
        
    # Merge X_test
    X_test_final = []
    for i in range(len(data['X_test'])):
        X_test_final.append(data['X_test'][i] + adv['X_test'][i])
        
    final_data = {
        "X_train": X_train_final,
        "Y_train": data['Y_train'],
        "X_test": X_test_final,
        "test_ids": data['test_ids']
    }
    
    print(f"Final Merged Feature Vector Size: {len(X_train_final[0])} dimensions.")
    
    with open('data/data.json', 'w') as f:
        json.dump(final_data, f)
        
    print("Successfully updated data.json with 24 dimensions.")

if __name__ == "__main__":
    merge_advanced_features()
