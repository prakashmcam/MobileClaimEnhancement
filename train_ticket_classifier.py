#!/usr/bin/env python3
"""
TensorFlow Lite Model Training Script for Ticket Classification
This script trains an image classifier to detect ticket images.
"""

import os
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np
import pathlib

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 4
EPOCHS = 50  # Increased from 20 to 50 for better learning with small dataset
LEARNING_RATE = 0.0001  # Reduced from 0.001 to 0.0001 for more stable training

# Paths
BASE_DIR = pathlib.Path(__file__).parent
DATA_DIR = BASE_DIR / "data" / "ticket_ds"
TRAIN_DIR = DATA_DIR / "train"
VALIDATION_DIR = DATA_DIR / "validation"
TEST_DIR = DATA_DIR / "test"
MODEL_DIR = BASE_DIR / "models"

# Create models directory if it doesn't exist
MODEL_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("TensorFlow Lite Ticket Classifier Training")
print("=" * 60)
print(f"TensorFlow version: {tf.__version__}")
print(f"Training data: {TRAIN_DIR}")
print(f"Validation data: {VALIDATION_DIR}")
print(f"Test data: {TEST_DIR}")
print(f"Image size: {IMG_SIZE}")
print(f"Batch size: {BATCH_SIZE}")
print(f"Epochs: {EPOCHS}")
print("=" * 60)

# Data augmentation for training
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.1),
])

# Load training dataset
train_ds = tf.keras.preprocessing.image_dataset_from_directory(
    TRAIN_DIR,
    labels='inferred',
    label_mode='categorical',  # Categorical for single or multiple classes
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=True,
    seed=42
)

# Load validation dataset
val_ds = tf.keras.preprocessing.image_dataset_from_directory(
    VALIDATION_DIR,
    labels='inferred',
    label_mode='categorical',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=False,
    seed=42
)

# Load test dataset
test_ds = tf.keras.preprocessing.image_dataset_from_directory(
    TEST_DIR,
    labels='inferred',
    label_mode='categorical',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=False
)

# Get class names
class_names = train_ds.class_names
num_classes = len(class_names)
print(f"\nDetected classes: {class_names}")
print(f"Number of classes: {num_classes}")

# Calculate class weights to handle imbalanced dataset
print("\nCalculating class weights for imbalanced dataset...")

# Count samples per class
class_counts = {}
for images, labels in train_ds:
    for label_vector in labels:
        class_idx = np.argmax(label_vector)
        class_name = class_names[class_idx]
        class_counts[class_name] = class_counts.get(class_name, 0) + 1

print(f"Training samples per class: {class_counts}")

# Calculate weights: inverse of class frequency
total_samples = sum(class_counts.values())
class_weights = {}
for idx, class_name in enumerate(class_names):
    count = class_counts.get(class_name, 1)
    weight = total_samples / (num_classes * count)
    class_weights[idx] = weight
    print(f"  {class_name}: {count} samples, weight: {weight:.4f}")

print(f"\nClass weights: {class_weights}")
print("⚠ High weight imbalance detected! Consider balancing your dataset.")

# Optimize dataset performance
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)
test_ds = test_ds.cache().prefetch(buffer_size=AUTOTUNE)

# Build the model using MobileNetV2 as base (optimized for mobile/edge devices)
print("\nBuilding model with MobileNetV2 base...")

# Use pre-trained MobileNetV2 as base
base_model = tf.keras.applications.MobileNetV2(
    input_shape=IMG_SIZE + (3,),
    include_top=False,
    weights='imagenet'
)

# Freeze the base model
base_model.trainable = False

# Build the complete model
inputs = keras.Input(shape=IMG_SIZE + (3,))
x = data_augmentation(inputs)
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
x = base_model(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
outputs = layers.Dense(num_classes, activation='softmax')(x)

model = keras.Model(inputs, outputs)

# Compile the model
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', 
             tf.keras.metrics.Precision(name='precision'),
             tf.keras.metrics.Recall(name='recall')]
)

print("\nModel Summary:")
model.summary()

# Callbacks
callbacks = [
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=3,
        min_lr=1e-7
    )
]

# Train the model
print("\n" + "=" * 60)
print("Starting training with class weights...")
print("=" * 60)

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    class_weight=class_weights,
    callbacks=callbacks,
    verbose=1
)

# Fine-tuning phase
print("\n" + "=" * 60)
print("Fine-tuning the model...")
print("=" * 60)

# Unfreeze the top layers of the base model
base_model.trainable = True
for layer in base_model.layers[:-20]:
    layer.trainable = False

# Recompile with lower learning rate
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE / 10),
    loss='categorical_crossentropy',
    metrics=['accuracy',
             tf.keras.metrics.Precision(name='precision'),
             tf.keras.metrics.Recall(name='recall')]
)

# Continue training
history_fine = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=10,
    class_weight=class_weights,
    callbacks=callbacks,
    verbose=1
)

# Evaluate on test set
print("\n" + "=" * 60)
print("Evaluating on test set...")
print("=" * 60)

test_loss, test_accuracy, test_precision, test_recall = model.evaluate(test_ds)
print(f"\nTest Results:")
print(f"  Loss: {test_loss:.4f}")
print(f"  Accuracy: {test_accuracy:.4f}")
print(f"  Precision: {test_precision:.4f}")
print(f"  Recall: {test_recall:.4f}")
if test_precision + test_recall > 0:
    print(f"  F1-Score: {2 * (test_precision * test_recall) / (test_precision + test_recall):.4f}")

# Save the Keras model
keras_model_path = MODEL_DIR / "ticket_classifier.keras"
saved_model_path = MODEL_DIR / "saved_model"

# Save in Keras format (Keras 3 native format)
print(f"\nSaving model in Keras format: {keras_model_path}")
model.save(str(keras_model_path))
print(f"✓ Keras model saved to: {keras_model_path}")

# Export to SavedModel format for TFLite conversion
print(f"Exporting to SavedModel format: {saved_model_path}")
model.export(str(saved_model_path))
print(f"✓ SavedModel exported to: {saved_model_path}")

# Convert to TensorFlow Lite
print("\n" + "=" * 60)
print("Converting to TensorFlow Lite...")
print("=" * 60)

# Create converter from SavedModel (already saved above)
converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))

# Optimization settings for mobile deployment
converter.optimizations = [tf.lite.Optimize.DEFAULT]

# Convert the model
print("Converting...")
try:
    tflite_model = converter.convert()
    print("✓ Conversion successful")
except Exception as e:
    print(f"⚠ Conversion with optimizations failed: {e}")
    print("Retrying without optimizations...")
    converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))
    tflite_model = converter.convert()
    print("✓ Conversion successful (without optimizations)")

# Save the TFLite model
tflite_model_path = MODEL_DIR / "ticket_classifier.tflite"
with open(tflite_model_path, 'wb') as f:
    f.write(tflite_model)

print(f"\n✓ TensorFlow Lite model saved to: {tflite_model_path}")

# Get model size
tflite_size = os.path.getsize(tflite_model_path) / (1024 * 1024)
print(f"  Model size: {tflite_size:.2f} MB")

# Create labels file
labels_path = MODEL_DIR / "labels.txt"
with open(labels_path, 'w') as f:
    for label in class_names:
        f.write(f"{label}\n")
print(f"✓ Labels file saved to: {labels_path}")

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

print(f"\nOutput details:")
print(f"  Shape: {output_details[0]['shape']}")
print(f"  Type: {output_details[0]['dtype']}")

# Test on a few images from test set
print("\nTesting on sample images...")
test_correct = 0
test_total = 0

for images, labels in test_ds.take(3):
    for i in range(len(images)):
        # Prepare input
        input_data = tf.image.resize(images[i:i+1], IMG_SIZE)
        input_data = tf.cast(input_data, tf.uint8)
        
        # Run inference
        interpreter.set_tensor(input_details[0]['index'], input_data)
        interpreter.invoke()
        
        # Get output
        output_data = interpreter.get_tensor(output_details[0]['index'])
        predicted_class = np.argmax(output_data[0])
        confidence = output_data[0][predicted_class]
        true_label = np.argmax(labels[i].numpy())
        
        test_total += 1
        if predicted_class == true_label:
            test_correct += 1
        
        print(f"  Image {test_total}: Predicted={class_names[predicted_class]}, Actual={class_names[true_label]}, Confidence={confidence:.2%}")

print(f"\nTFLite Model Accuracy on samples: {test_correct}/{test_total} = {test_correct/test_total*100:.1f}%")

print("\n" + "=" * 60)
print("Training Complete!")
print("=" * 60)
print(f"\nModel files created:")
print(f"  1. {tflite_model_path} (TensorFlow Lite model)")
print(f"  2. {keras_model_path} (Full Keras model)")
print(f"  3. {labels_path} (Class labels)")
print("\nYou can now use the .tflite model in your mobile application.")
print("=" * 60)
