import os
import numpy as np
import pandas as pd
import joblib
import json
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error
from PIL import Image, ImageDraw

# Directories
MODEL_DIR = "models"
DATA_DIR = "data"
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# 1. Synthetic Data for Crop Prediction
def generate_crop_data(n_samples=1000):
    np.random.seed(42)
    # Features: Nitrogen, Phosphorus, Potassium, Temperature, Humidity, pH, Rainfall
    data = {
        'N': np.random.randint(0, 140, n_samples),
        'P': np.random.randint(5, 145, n_samples),
        'K': np.random.randint(5, 205, n_samples),
        'temperature': np.random.uniform(8.8, 43.7, n_samples),
        'humidity': np.random.uniform(14.2, 99.9, n_samples),
        'ph': np.random.uniform(3.5, 9.9, n_samples),
        'rainfall': np.random.uniform(20.2, 298.5, n_samples)
    }
    df = pd.DataFrame(data)
    
    # Simple rule-based label generation for "toy" logic
    # Rice needs high rainfall, etc.
    conditions = [
        (df['rainfall'] > 200) & (df['temperature'] > 20),
        (df['rainfall'] < 50) & (df['temperature'] > 25),
        (df['ph'] < 5.5) & (df['temperature'] < 20),
        (df['N'] > 100)
    ]
    choices = ['rice', 'maize', 'grapes', 'cotton']
    df['label'] = np.select(conditions, choices, default='coffee')
    
    # Save to CSV
    df.to_csv(os.path.join(DATA_DIR, "crop_data.csv"), index=False)
    print(f"Crop data saved to {DATA_DIR}/crop_data.csv")
    
    return df

def train_crop_model():
    print("Training Crop Model...")
    df = generate_crop_data()
    X = df.drop('label', axis=1)
    y = df['label']
    
    clf = RandomForestClassifier(n_estimators=20, random_state=42)
    clf.fit(X, y)
    
    score = clf.score(X, y)
    print(f"Crop Model Accuracy: {score:.2f}")
    
    joblib.dump(clf, os.path.join(MODEL_DIR, "crop_model.pkl"))
    print("Crop model saved.")

# 2. Synthetic Data for Yield Prediction
def generate_yield_data(n_samples=1000):
    np.random.seed(42)
    # Features: Crop_Type (encoded), Area, Rainfall, Temperature
    # Simplified features
    crop_names = ['Rice', 'Wheat', 'Maize', 'Soybean']
    data = {
        'Crop_Type': np.random.choice(crop_names, n_samples),
        'Area': np.random.uniform(1, 100, n_samples),
        'Rainfall': np.random.uniform(100, 300, n_samples),
        'Fertilizer': np.random.uniform(50, 200, n_samples)
    }
    df = pd.DataFrame(data)
    
    # Yield formula: random linear combination + crop bias
    # Crop factor: Rice needs more rain, Maize needs more fertilizer etc.
    crop_factor = df['Crop_Type'].map({'Rice': 1.2, 'Wheat': 1.0, 'Maize': 0.8, 'Soybean': 1.1})
    
    df['Yield'] = ((2 * df['Area']) + (0.5 * df['Rainfall']) + (0.8 * df['Fertilizer'])) * crop_factor + np.random.normal(0, 10, n_samples)
    
    # Save to CSV with string names (User Request)
    df.to_csv(os.path.join(DATA_DIR, "yield_data.csv"), index=False)
    print(f"Yield data saved to {DATA_DIR}/yield_data.csv")
    
    return df

def train_yield_model():
    print("Training Yield Model...")
    df = generate_yield_data()
    
    # Convert 'Crop_Type' to numeric for training
    # 0:Rice, 1:Wheat, 2:Maize, 3:Soybean (Must match app.py mapping)
    crop_map = {'Rice': 0, 'Wheat': 1, 'Maize': 2, 'Soybean': 3}
    df['Crop_Type_Encoded'] = df['Crop_Type'].map(crop_map)
    
    X = df[['Crop_Type_Encoded', 'Area', 'Rainfall', 'Fertilizer']]
    # X columns must match what we pass in predict (which passes raw 0,1,2,3 as 'Crop_Type')
    # So rename 'Crop_Type_Encoded' -> 'Crop_Type' or just use the values
    X.columns = ['Crop_Type', 'Area', 'Rainfall', 'Fertilizer']
    
    y = df['Yield']
    
    reg = RandomForestRegressor(n_estimators=20, random_state=42)
    reg.fit(X, y)
    
    joblib.dump(reg, os.path.join(MODEL_DIR, "yield_model.pkl"))
    print("Yield model saved.")

# 3. Toy Image Model (Disease Detection)
# Since we don't want to download large datasets, we'll create a dummy model logic
# or a very simple model trained on generated images.
# For simplicity and speed in this scaffold, we will use a "Mock" model logic in the API
# but here is code that simulates creating a "model" file which might just contain class names
# or we could actually train a tiny CNN on 10 generated images.
# Let's go with a tiny CNN to show "real" code structure.



def generate_toy_images(n_per_class=10):
    classes = ['healthy', 'disease_a', 'disease_b']
    images = []
    labels = []
    
    for idx, label in enumerate(classes):
        for i in range(n_per_class):
            img = Image.new('RGB', (64, 64), color=(0, 0, 0))
            d = ImageDraw.Draw(img)
            if label == 'healthy':
                d.rectangle([10, 10, 54, 54], fill='green')
            elif label == 'disease_a':
                d.ellipse([10, 10, 54, 54], fill='brown')
            elif label == 'disease_b':
                d.rectangle([10, 10, 54, 54], fill='yellow')
            
            # Normalize
            img_array = np.array(img) / 255.0
            images.append(img_array)
            labels.append(idx)
            
    return np.array(images), np.array(labels), classes

    return np.array(images), np.array(labels), classes

def train_disease_model():
    print("Training Disease Model (Lightweight)...")
    
    # Save images to disk so user can see them
    img_dir = os.path.join(DATA_DIR, "disease_images")
    if not os.path.exists(img_dir):
        os.makedirs(img_dir)
    
    X_imgs, y, class_names = generate_toy_images(n_per_class=50) # Increased samples for ML
    
    print(f"Saving synthetic images to {img_dir}...")
    for i, (img_array, label_idx) in enumerate(zip(X_imgs, y)):
        label_name = class_names[label_idx]
        label_dir = os.path.join(img_dir, label_name)
        os.makedirs(label_dir, exist_ok=True)
        
        # Convert back to uint8 0-255 image for saving
        pil_img = Image.fromarray((img_array * 255).astype('uint8'))
        filename = f"sample_{i}.png"
        pil_img.save(os.path.join(label_dir, filename))
        

    
    # Save metadata to CSV
    # Note: 'images' variable was reused from generate_toy_images return, so lets use a new list for metadata
    # Actually, let's just rebuild it cleanly
    metadata = []
    for i, (img_array, label_idx) in enumerate(zip(X_imgs, y)):
        label_name = class_names[label_idx]
        filename = f"sample_{i}.png"
        metadata.append({'image_path': os.path.join("disease_images", label_name, filename), 'label': label_name})
    
    pd.DataFrame(metadata).to_csv(os.path.join(DATA_DIR, "disease_data.csv"), index=False)
    print(f"Disease metadata saved to {DATA_DIR}/disease_data.csv")
    
    # Flatten images for Scikit-Learn (Batch, Height, Width, Channel) -> (Batch, H*W*C)
    n_samples = len(X_imgs)
    X_flat = X_imgs.reshape((n_samples, -1))
    
    # Save class names
    with open(os.path.join(MODEL_DIR, "disease_classes.json"), 'w') as f:
        json.dump(class_names, f)
        
    # Use Random Forest instead of CNN for easy local setup without heavy deps
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_flat, y)
    
    joblib.dump(clf, os.path.join(MODEL_DIR, "disease_model.pkl"))
    print("Disease model saved.")

if __name__ == "__main__":
    train_crop_model()
    train_yield_model()
    train_disease_model()
    print("All models trained.")
