#!/usr/bin/env python3
"""
Quick retrain - just save the model in correct format and convert to TFLite
This will be very fast since the dataset is small and cached
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import pathlib

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 4
EPOCHS = 5  # Reduced since we know it converges fast

# Paths
BASE_DIR = pathlib.Path(__file__).parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data" / "ticket_ds"
TRAIN_DIR = DATA_DIR / "train"
VALIDATION_DIR = DATA_DIR / "validation"

MODEL_DIR.mkdir(exist_ok=True)

print("=" * 60)
print("Quick Model Retraining and Conversion")
print("=" * 60)

# Data augmentation
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.1),
])

# Load datasets (will be cached, so very fast)
train_ds = tf.keras.preprocessing.image_dataset_from_directory(
    TRAIN_DIR,
    labels='inferred',
    label_mode='categorical',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=True,
    seed=42
)

val_ds = tf.keras.preprocessing.image_dataset_from_directory(
    VALIDATION_DIR,
    labels='inferred',
    label_mode='categorical',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    shuffle=False,
    seed=42
)

class_names = train_ds.class_names
num_classes = len(class_names)

# Optimize datasets
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

# Build model
base_model = tf.keras.applications.MobileNetV2(
    input_shape=IMG_SIZE + (3,),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False

inputs = keras.Input(shape=IMG_SIZE + (3,))
x = data_augmentation(inputs)
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
x = base_model(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
outputs = layers.Dense(num_classes, activation='softmax')(x)

model = keras.Model(inputs, outputs)

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print("\nTraining (will be very fast with cached data)...")
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    verbose=2
)

# Save in Keras 3 format
keras_model_path = MODEL_DIR / "ticket_classifier.keras"
print(f"\nSaving model: {keras_model_path}")
model.save(str(keras_model_path))
print("✓ Model saved")

# Export to SavedModel for TFLite conversion
saved_model_path = MODEL_DIR / "saved_model"
print(f"Exporting SavedModel: {saved_model_path}")
model.export(str(saved_model_path))
print("✓ SavedModel exported")

# Convert to TFLite
print("\nConverting to TensorFlow Lite...")
converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))
converter.optimizations = [tf.lite.Optimize.DEFAULT]

try:
    tflite_model = converter.convert()
    print("✓ Conversion successful")
except Exception as e:
    print(f"⚠ Optimization failed: {e}")
    converter = tf.lite.TFLiteConverter.from_saved_model(str(saved_model_path))
    tflite_model = converter.convert()
    print("✓ Conversion successful (without optimizations)")

# Save TFLite model
tflite_model_path = MODEL_DIR / "ticket_classifier.tflite"
with open(tflite_model_path, 'wb') as f:
    f.write(tflite_model)

tflite_size = len(tflite_model) / (1024 * 1024)
print(f"✓ TFLite model saved: {tflite_model_path} ({tflite_size:.2f} MB)")

# Save labels
labels_path = MODEL_DIR / "labels.txt"
with open(labels_path, 'w') as f:
    for label in class_names:
        f.write(f"{label}\n")
print(f"✓ Labels saved: {labels_path}")

print("\n" + "=" * 60)
print("✅ SUCCESS!")
print("=" * 60)
print(f"\nFiles created:")
print(f"  • ticket_classifier.tflite ({tflite_size:.2f} MB)")
print(f"  • ticket_classifier.keras")
print(f"  • saved_model/")
print(f"  • labels.txt")
print("\nYour model is ready for deployment!")
print("=" * 60)
