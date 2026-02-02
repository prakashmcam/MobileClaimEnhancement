#!/usr/bin/env python3
"""
Simple conversion script - loads the trained model and converts to TFLite
"""

import os
import tensorflow as tf
import pathlib

# Paths
BASE_DIR = pathlib.Path(__file__).parent
MODEL_DIR = BASE_DIR / "models"
keras_model_path = MODEL_DIR / "ticket_classifier.h5"
tflite_model_path = MODEL_DIR / "ticket_classifier.tflite"

print("=" * 60)
print("Simple TFLite Conversion")
print("=" * 60)

# Load using tf.keras with custom objects
print(f"\nLoading model from: {keras_model_path}")

try:
    # Try loading with compile=False to avoid issues
    model = tf.keras.models.load_model(keras_model_path, compile=False)
    print("✓ Model loaded (without compilation)")
except Exception as e:
    print(f"Error loading .h5 file: {e}")
    print("\nTrying to load from SavedModel format if available...")
    
    saved_model_dir = MODEL_DIR / "saved_model"
    if saved_model_dir.exists():
        model = tf.keras.models.load_model(str(saved_model_dir))
        print("✓ Loaded from SavedModel")
    else:
        print("❌ No SavedModel found. Please retrain the model.")
        exit(1)

# Display model summary
print("\nModel Summary:")
model.summary()

# Save in SavedModel format
saved_model_path = MODEL_DIR / "temp_saved_model"
print(f"\nSaving to SavedModel format: {saved_model_path}")
model.save(str(saved_model_path), save_format='tf')
print("✓ SavedModel created")

# Convert to TFLite
print("\nConverting to TensorFlow Lite...")
converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))

# Try with optimizations
try:
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    print("✓ Conversion successful (with optimizations)")
except Exception as e:
    print(f"⚠ Optimization failed: {e}")
    print("Trying without optimizations...")
    converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))
    tflite_model = converter.convert()
    print("✓ Conversion successful (without optimizations)")

# Save TFLite model
with open(tflite_model_path, 'wb') as f:
    f.write(tflite_model)

print(f"\n✓ TensorFlow Lite model saved to: {tflite_model_path}")

# Get model size
tflite_size = os.path.getsize(tflite_model_path) / (1024 * 1024)
print(f"  Model size: {tflite_size:.2f} MB")

print("\n" + "=" * 60)
print("Conversion Complete!")
print("=" * 60)
