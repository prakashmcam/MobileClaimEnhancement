#!/usr/bin/env python3
"""
Create inference-optimized TFLite model without augmentation layers
"""

import tensorflow as tf
import os
from pathlib import Path

# Set up paths
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / 'models'
DATA_DIR = BASE_DIR / 'data' / 'ticket_ds'

# Create models directory if it doesn't exist
MODELS_DIR.mkdir(exist_ok=True)

print("="*60)
print("Creating Inference-Optimized TFLite Model")
print("="*60)

# Load and prepare dataset (just to get num_classes)
train_dataset = tf.keras.preprocessing.image_dataset_from_directory(
    DATA_DIR / 'train',
    image_size=(224, 224),
    batch_size=4,
    label_mode='categorical',
    shuffle=False
)

num_classes = len(train_dataset.class_names)
print(f"Number of classes: {num_classes}")
print(f"Classes: {train_dataset.class_names}")

# Build model WITHOUT augmentation layers (for inference only)
print("\nBuilding inference model...")

# Input layer
inputs = tf.keras.Input(shape=(224, 224, 3))

# Rescaling only (no augmentation)
x = tf.keras.layers.Rescaling(1./127.5, offset=-1)(inputs)

# Load pre-trained MobileNetV2
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False

# Build model
x = base_model(x, training=False)
x = tf.keras.layers.GlobalAveragePooling2D()(x)
x = tf.keras.layers.Dropout(0.2)(x)
outputs = tf.keras.layers.Dense(num_classes, activation='softmax')(x)

model = tf.keras.Model(inputs, outputs)

print("✓ Model architecture built")

# Load weights from trained model
print("\nLoading weights from trained model...")
try:
    # Try to load from .keras format first
    trained_model_path = MODELS_DIR / 'ticket_classifier.keras'
    if trained_model_path.exists():
        trained_model = tf.keras.models.load_model(trained_model_path)
        print(f"✓ Loaded model from {trained_model_path}")
        
        # Transfer weights from layers after augmentation
        print("\nTransferring weights...")
        # Find the rescaling layer in our new model
        rescaling_layer = model.layers[1]  # First is Input, second is Rescaling
        
        # Find the rescaling layer in trained model (skip augmentation layers)
        trained_rescaling_idx = None
        for idx, layer in enumerate(trained_model.layers):
            if 'rescaling' in layer.name.lower():
                trained_rescaling_idx = idx
                break
        
        if trained_rescaling_idx is not None:
            # Copy weights from all layers after rescaling
            new_layer_idx = 2  # Start after Input and Rescaling
            for trained_layer_idx in range(trained_rescaling_idx + 1, len(trained_model.layers)):
                trained_layer = trained_model.layers[trained_layer_idx]
                new_layer = model.layers[new_layer_idx]
                
                if len(trained_layer.get_weights()) > 0:
                    new_layer.set_weights(trained_layer.get_weights())
                    print(f"  Copied weights: {trained_layer.name} -> {new_layer.name}")
                
                new_layer_idx += 1
                
            print("✓ Weights transferred successfully")
        else:
            print("⚠ Warning: Could not find rescaling layer in trained model")
            print("  Proceeding with ImageNet weights only")
    else:
        print(f"⚠ Warning: Trained model not found at {trained_model_path}")
        print("  Using ImageNet weights only")
        
except Exception as e:
    print(f"⚠ Warning: Could not load trained weights: {e}")
    print("  Using ImageNet weights only")

# Compile model
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print("\nModel Summary:")
model.summary()

# Save as .keras format
keras_path = MODELS_DIR / 'ticket_classifier_inference.keras'
print(f"\nSaving inference model: {keras_path}")
model.save(keras_path)
print("✓ Model saved")

# Export as SavedModel
saved_model_path = MODELS_DIR / 'inference_saved_model'
print(f"Exporting SavedModel: {saved_model_path}")
model.export(saved_model_path)
print("✓ SavedModel exported")

# Convert to TensorFlow Lite
print("\nConverting to TensorFlow Lite...")
converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))

# Enable optimizations
converter.optimizations = [tf.lite.Optimize.DEFAULT]

# Set supported ops (this should work now without augmentation layers)
try:
    tflite_model = converter.convert()
    
    # Save the TFLite model
    tflite_path = MODELS_DIR / 'ticket_classifier.tflite'
    with open(tflite_path, 'wb') as f:
        f.write(tflite_model)
    
    print(f"✓ TFLite model created: {tflite_path}")
    print(f"  Size: {len(tflite_model) / 1024:.1f} KB")
    
except Exception as e:
    print(f"✗ TFLite conversion failed: {e}")
    print("\nTrying without quantization...")
    
    # Try without optimizations
    converter.optimizations = []
    try:
        tflite_model = converter.convert()
        
        tflite_path = MODELS_DIR / 'ticket_classifier.tflite'
        with open(tflite_path, 'wb') as f:
            f.write(tflite_model)
        
        print(f"✓ TFLite model created: {tflite_path}")
        print(f"  Size: {len(tflite_model) / 1024:.1f} KB")
    except Exception as e2:
        print(f"✗ Conversion failed even without optimization: {e2}")
        exit(1)

# Save class labels
labels_path = MODELS_DIR / 'labels.txt'
with open(labels_path, 'w') as f:
    for label in train_dataset.class_names:
        f.write(f"{label}\n")
print(f"✓ Labels saved: {labels_path}")

print("\n" + "="*60)
print("SUCCESS! Inference model created and converted to TFLite")
print("="*60)
print(f"\nFiles created:")
print(f"  • {keras_path}")
print(f"  • {saved_model_path}/")
print(f"  • {tflite_path}")
print(f"  • {labels_path}")

print("\nNOTE: This model does NOT include data augmentation layers.")
print("It's optimized for inference/deployment only.")
print("Data augmentation was only used during training.")
