#!/usr/bin/env python3
"""
Convert the trained Keras model to TensorFlow Lite format
"""

import os
import tensorflow as tf
from tensorflow import keras
import pathlib
import numpy as np

# Paths
BASE_DIR = pathlib.Path(__file__).parent
MODEL_DIR = BASE_DIR / "models"
keras_model_path = MODEL_DIR / "ticket_classifier.h5"
tflite_model_path = MODEL_DIR / "ticket_classifier.tflite"
labels_path = MODEL_DIR / "labels.txt"

print("=" * 60)
print("Converting Keras Model to TensorFlow Lite")
print("=" * 60)

# Load the Keras model
print(f"\nLoading Keras model from: {keras_model_path}")
model = keras.models.load_model(keras_model_path)
print("✓ Model loaded successfully")

# Get class names from labels file if it exists
if labels_path.exists():
    with open(labels_path, 'r') as f:
        class_names = [line.strip() for line in f.readlines()]
    print(f"✓ Detected classes: {class_names}")
else:
    print("⚠ Labels file not found, will create from model")

# Convert to TensorFlow Lite
print("\n" + "=" * 60)
print("Converting to TensorFlow Lite...")
print("=" * 60)

# Save model in SavedModel format first (more compatible)
saved_model_path = MODEL_DIR / "saved_model"
print(f"Exporting to SavedModel format...")
tf.saved_model.save(model, str(saved_model_path))
print("✓ SavedModel created")

# Create converter from SavedModel
converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))

# Optimization settings for mobile deployment
converter.optimizations = [tf.lite.Optimize.DEFAULT]

print("Converting to TFLite...")
try:
    tflite_model = converter.convert()
    print("✓ Conversion successful")
except Exception as e:
    print(f"⚠ Error during conversion: {e}")
    print("Trying alternative conversion method...")
    
    # Alternative: simpler conversion without optimizations
    converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))
    tflite_model = converter.convert()
    print("✓ Conversion successful (without optimizations)")

# Save the TFLite model
with open(tflite_model_path, 'wb') as f:
    f.write(tflite_model)

print(f"\n✓ TensorFlow Lite model saved to: {tflite_model_path}")

# Get model size
tflite_size = os.path.getsize(tflite_model_path) / (1024 * 1024)
print(f"  Model size: {tflite_size:.2f} MB")

# Test the TFLite model
print("\n" + "=" * 60)
print("Testing TensorFlow Lite model...")
print("=" * 60)

# Load TFLite model and allocate tensors
interpreter = tf.lite.Interpreter(model_path=str(tflite_model_path))
interpreter.allocate_tensors()

# Get input and output details
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print(f"\nInput details:")
print(f"  Shape: {input_details[0]['shape']}")
print(f"  Type: {input_details[0]['dtype']}")
print(f"  Name: {input_details[0]['name']}")

print(f"\nOutput details:")
print(f"  Shape: {output_details[0]['shape']}")
print(f"  Type: {output_details[0]['dtype']}")
print(f"  Name: {output_details[0]['name']}")

# Test with a dummy input
print("\nTesting with dummy input...")
input_shape = input_details[0]['shape']
input_data = np.array(np.random.random_sample(input_shape), dtype=np.float32)

interpreter.set_tensor(input_details[0]['index'], input_data)
interpreter.invoke()

output_data = interpreter.get_tensor(output_details[0]['index'])
print(f"✓ Inference successful")
print(f"  Output shape: {output_data.shape}")
print(f"  Sample output: {output_data[0]}")

print("\n" + "=" * 60)
print("Conversion Complete!")
print("=" * 60)
print(f"\nModel file ready:")
print(f"  {tflite_model_path}")
print(f"\nYou can now use this model in your mobile application.")
print("=" * 60)
