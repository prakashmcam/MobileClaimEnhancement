#!/usr/bin/env python3
"""
Load the trained H5 model and convert it to TFLite format
"""

import os
import tensorflow as tf
from tensorflow import keras
import pathlib
import numpy as np

# Paths
BASE_DIR = pathlib.Path(__file__).parent
MODEL_DIR = BASE_DIR / "models"
h5_model_path = MODEL_DIR / "ticket_classifier.h5"
keras_model_path = MODEL_DIR / "ticket_classifier.keras"
saved_model_path = MODEL_DIR / "saved_model"
tflite_model_path = MODEL_DIR / "ticket_classifier.tflite"
labels_path = MODEL_DIR / "labels.txt"

print("=" * 60)
print("Converting Trained Model to TensorFlow Lite")
print("=" * 60)

# Load the existing H5 model (without compilation to avoid custom layer issues)
print(f"\nLoading model from: {h5_model_path}")
try:
    # Load without compilation
    model = keras.models.load_model(str(h5_model_path), compile=False)
    print("✓ Model loaded successfully")
    
    # Save in new Keras format
    print(f"\nSaving in Keras 3 format: {keras_model_path}")
    model.save(str(keras_model_path))
    print("✓ Keras model saved")
    
    # Export to SavedModel format
    print(f"\nExporting to SavedModel format: {saved_model_path}")
    model.export(str(saved_model_path))
    print("✓ SavedModel exported")
    
except Exception as e:
    print(f"Error: {e}")
    print("\nPlease retrain the model with the updated script.")
    exit(1)

# Convert to TFLite
print("\n" + "=" * 60)
print("Converting to TensorFlow Lite...")
print("=" * 60)

converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))

# Try with optimizations first
try:
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    print("✓ Conversion successful (with optimizations)")
except Exception as e:
    print(f"⚠ Optimization failed: {e}")
    print("Retrying without optimizations...")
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

# Create labels file
if not labels_path.exists():
    with open(labels_path, 'w') as f:
        f.write("ticket\n")
    print(f"✓ Labels file created: {labels_path}")

# Test the TFLite model
print("\n" + "=" * 60)
print("Testing TensorFlow Lite model...")
print("=" * 60)

interpreter = tf.lite.Interpreter(model_path=str(tflite_model_path))
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print(f"\nModel I/O Details:")
print(f"  Input shape: {input_details[0]['shape']}")
print(f"  Input type: {input_details[0]['dtype']}")
print(f"  Output shape: {output_details[0]['shape']}")
print(f"  Output type: {output_details[0]['dtype']}")

# Test with dummy input
input_shape = input_details[0]['shape']
input_data = np.array(np.random.random_sample(input_shape), dtype=np.float32)

interpreter.set_tensor(input_details[0]['index'], input_data)
interpreter.invoke()

output_data = interpreter.get_tensor(output_details[0]['index'])
print(f"\n✓ Inference test successful")
print(f"  Output: {output_data[0]}")

print("\n" + "=" * 60)
print("✅ CONVERSION COMPLETE!")
print("=" * 60)
print(f"\nFiles created:")
print(f"  • {tflite_model_path} ({tflite_size:.2f} MB)")
print(f"  • {keras_model_path}")
print(f"  • {saved_model_path}/")
print(f"  • {labels_path}")
print("\nYour TFLite model is ready for mobile deployment!")
print("=" * 60)
