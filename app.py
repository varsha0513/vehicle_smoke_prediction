from fastapi import FastAPI, File, UploadFile
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import json

# Load model
model = tf.keras.models.load_model("best_model.h5")

# Load class names
with open("class_names.json", "r") as f:
    class_names = json.load(f)

app = FastAPI()

IMG_SIZE = 224

def preprocess_image(image):
    image = image.resize((IMG_SIZE, IMG_SIZE))
    image = np.array(image) / 255.0
    image = np.expand_dims(image, axis=0)
    return image

@app.get("/")
def home():
    return {"message": "Smoke Detection API is running"}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    image = Image.open(io.BytesIO(await file.read())).convert("RGB")
    
    processed = preprocess_image(image)
    
    prediction = model.predict(processed)
    predicted_class = class_names[np.argmax(prediction)]
    confidence = float(np.max(prediction))
    
    return {
        "prediction": predicted_class,
        "confidence": confidence
    }