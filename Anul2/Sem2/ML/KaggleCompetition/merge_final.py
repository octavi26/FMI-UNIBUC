import json

def merge_all_features():
    print("Loading primary data (11 features)...")
    with open('data/data.json', 'r') as f:
        primary = json.load(f)
        
    print("Loading physical features (6 features)...")
    with open('data/physical_features.json', 'r') as f:
        physical = json.load(f)
        
    # Merge X_train
    X_train_final = []
    for i in range(len(primary['X_train'])):
        X_train_final.append(primary['X_train'][i] + physical['X_train'][i])
        
    # Merge X_test
    X_test_final = []
    for i in range(len(primary['X_test'])):
        X_test_final.append(primary['X_test'][i] + physical['X_test'][i])
        
    final_data = {
        "X_train": X_train_final,
        "Y_train": primary['Y_train'],
        "X_test": X_test_final,
        "test_ids": primary['test_ids']
    }
    
    print(f"Final Feature Vector Size: {len(X_train_final[0])} dimensions.")
    
    with open('data/data.json', 'w') as f:
        json.dump(final_data, f)
        
    print("Successfully created final 17D dataset in data.json")

if __name__ == "__main__":
    merge_all_features()
