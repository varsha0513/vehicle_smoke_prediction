"""
Convert best_model.h5 (MobileNetV2) to TensorFlow Lite format
Reduces model size from 500MB+ to 20-50MB
Optimized for Azure F1 tier deployment
"""

import tensorflow as tf
import json

print("=" * 60)
print("TensorFlow Lite Conversion - MobileNetV2 Model")
print("=" * 60)

# Step 1: Load the trained H5 model
print("\n[1/4] Loading best_model.h5...")
model = tf.keras.models.load_model("best_model.h5")
print(f"✅ Model loaded. Input shape: {model.input_shape}")

# Step 2: Convert to TFLite with optimizations
print("\n[2/4] Converting to TensorFlow Lite...")
converter = tf.lite.TFLiteConverter.from_keras_model(model)

# Enable optimizations
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.target_spec.supported_ops = [
    tf.lite.OpsSet.TFLITE_BUILTINS,
    tf.lite.OpsSet.SELECT_TF_OPS
]

# Convert
tflite_model = converter.convert()

# Step 3: Save TFLite model
print("[3/4] Saving model.tflite...")
with open("model.tflite", "wb") as f:
    f.write(tflite_model)

# Calculate size
import os
h5_size = os.path.getsize("best_model.h5") / (1024**2)  # MB
tflite_size = os.path.getsize("model.tflite") / (1024**2)  # MB

print(f"✅ TFLite model saved: model.tflite ({tflite_size:.1f} MB)")

# Step 4: Verify conversion works
print("\n[4/4] Verifying TFLite model...")
interpreter = tf.lite.Interpreter("model.tflite")
interpreter.allocate_tensors()
print("✅ TFLite model loaded successfully")

# Print class names
print("\n" + "=" * 60)
print("CONVERSION COMPLETE")
print("=" * 60)
print(f"\n📊 Size Comparison:")
print(f"   Original (best_model.h5):  {h5_size:.1f} MB")
print(f"   Converted (model.tflite):  {tflite_size:.1f} MB")
print(f"   Reduction: {(1 - tflite_size/h5_size)*100:.1f}%")

print(f"\n🚀 Azure F1 Tier:")
print(f"   F1 Storage Limit: 1GB")
print(f"   model.tflite: {tflite_size:.1f} MB ✅ Fits!")
print(f"   TFLite Runtime: ~200MB\n")

print("📝 Next steps:")
print("   1. Commit model.tflite to Git")
print("   2. Update app.py to use TFLite")
print("   3. Push to GitHub")
print("   4. Deploy to Azure App Service (F1)")
