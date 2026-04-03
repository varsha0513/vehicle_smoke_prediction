from fastapi import FastAPI, File, UploadFile
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import json

# Load TFLite model
interpreter = tf.lite.Interpreter(model_path="model.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Load class names
with open("class_names.json", "r") as f:
    class_names = json.load(f)

app = FastAPI()

IMG_SIZE = 224


def preprocess_image(image):
    image = image.resize((IMG_SIZE, IMG_SIZE))
    image = np.array(image, dtype=np.float32) / 255.0
    image = np.expand_dims(image, axis=0)
    return image


@app.get("/")
def home():
    return {"message": "Smoke Detection API is running"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    image = Image.open(io.BytesIO(await file.read())).convert("RGB")

    processed = preprocess_image(image)

    # Run TFLite inference
    interpreter.set_tensor(input_details[0]["index"], processed)
    interpreter.invoke()
    prediction = interpreter.get_tensor(output_details[0]["index"])

    class_index = int(np.argmax(prediction))
    predicted_class = class_names[class_index]
    confidence = float(np.max(prediction))

    return {
        "prediction": predicted_class,
        "confidence": confidence
    }
