from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd
from PIL import Image
import io
import json
import os

app = FastAPI(title="AgriPredict ML Service")

# Load Models
MODEL_DIR = "models"
try:
    crop_model = joblib.load(os.path.join(MODEL_DIR, "crop_model.pkl"))
    yield_model = joblib.load(os.path.join(MODEL_DIR, "yield_model.pkl"))
    # Load scikit-learn model instead of keras
    disease_model = joblib.load(os.path.join(MODEL_DIR, "disease_model.pkl"))
    
    with open(os.path.join(MODEL_DIR, "disease_classes.json"), 'r') as f:
        disease_classes = json.load(f)
    print("Models loaded successfully.")
except Exception as e:
    print(f"Error loading models: {e}. Make sure to run train.py first.")
    crop_model = None
    yield_model = None
    disease_model = None
    disease_classes = []

class CropFeatures(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float

class YieldFeatures(BaseModel):
    Crop: str # Rice, Wheat, Maize, Soybean
    Area: float
    Rainfall: float
    Fertilizer: float

@app.get("/")
def read_root():
    return {"message": "AgriPredict ML Service is running", "models_loaded": crop_model is not None}

@app.post("/predict/crop")
def predict_crop(features: CropFeatures):
    if not crop_model:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Prepare data
    data = pd.DataFrame([features.dict()])
    prediction = crop_model.predict(data)
    probas = crop_model.predict_proba(data)
    confidence = np.max(probas)
    
    return {
        "recommended_crop": prediction[0],
        "confidence": float(confidence),
        "alternatives": [] # Could sort probas for alternatives
    }

@app.post("/predict/yield")
def predict_yield(features: YieldFeatures):
    if not yield_model:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Map crop string to int encoding
    crop_map = {'Rice': 0, 'Wheat': 1, 'Maize': 2, 'Soybean': 3}
    crop_encoded = crop_map.get(features.Crop, 0) # Default to Rice if unknown
    
    data_dict = {
        'Crop_Type': crop_encoded,
        'Area': features.Area,
        'Rainfall': features.Rainfall,
        'Fertilizer': features.Fertilizer
    }
    
    data = pd.DataFrame([data_dict])
    prediction = yield_model.predict(data)
    
    return {
        "predicted_yield": float(prediction[0]),
        "unit": "tonnes"
    }

@app.post("/predict/disease")
async def predict_disease(image: UploadFile = File(...)):
    if not disease_model:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        image_data = await image.read()
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image = image.resize((64, 64))
        
        # Flatten for Scikit-learn model
        image_array = np.array(image) / 255.0
        # (1, 64, 64, 3) -> (1, 64*64*3)
        image_flat = image_array.reshape(1, -1)
        
        probas = disease_model.predict_proba(image_flat)
        class_idx = np.argmax(probas[0])
        confidence = float(np.max(probas[0]))
        label = disease_classes[class_idx]
        
        disease_info = {
            "healthy": {
                "diagnosis": "Healthy Plant",
                "symptoms": "Leaves appear green and vibrant with no visible spots or discoloration.",
                "treatment": "Continue standard care. Maintain regular watering schedule and monitor for pests."
            },
            "disease_a": {
                "diagnosis": "Brown Spot (Fungal)",
                "symptoms": "Small, oval, dark brown spots on leaves, often with a yellow halo. Leaves may wither and dry out.",
                "treatment": "1. Remove and destroy infected leaves.\n2. Apply organic copper-based fungicide.\n3. Improve air circulation and avoid overhead watering."
            },
            "disease_b": {
                "diagnosis": "Bacterial Blight",
                "symptoms": "Water-soaked lesions that turn brown and necrotic. Leaves may droop or curl.",
                "treatment": "1. Prune infected areas using sterilized tools.\n2. Apply copper sprays early in the infection.\n3. Avoid working in the field when plants are wet."
            }
        }
        
        info = disease_info.get(label, {
            "diagnosis": "Unknown Condition",
            "symptoms": "Symptoms not recognized by the model.",
            "treatment": "Please consult a local agronomist for manual inspection."
        })
        
        return {
            "label": info["diagnosis"],
            "confidence": confidence,
            "symptoms": info["symptoms"],
            "treatment": info["treatment"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
