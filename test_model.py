#!/usr/bin/env python3
"""
Test the TensorFlow Lite ticket classifier model on a single image.
Usage: python test_model.py <path_to_image>
"""

import sys
import tensorflow as tf
import numpy as np
from PIL import Image
import pathlib

def load_and_preprocess_image(image_path, img_size=(224, 224), input_type=np.float32):
    """Load and preprocess an image for model inference."""
    try:
        # Load image
        img = Image.open(image_path)
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize
        img = img.resize(img_size)
        
        # Convert to array
        if input_type == np.float32:
            img_array = np.array(img, dtype=np.float32) / 255.0  # Normalize to [0, 1]
        else:
            img_array = np.array(img, dtype=np.uint8)
        
        # Add batch dimension
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    except Exception as e:
        print(f"Error loading image: {e}")
        return None

def predict_ticket(model_path, image_path):
    """Run inference on an image using the TFLite model."""
    
    # Load TFLite model
    interpreter = tf.lite.Interpreter(model_path=str(model_path))
    interpreter.allocate_tensors()
    
    # Get input and output details
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    print(f"\nModel: {model_path}")
    print(f"Input shape: {input_details[0]['shape']}")
    print(f"Input type: {input_details[0]['dtype']}")
    print(f"Output shape: {output_details[0]['shape']}")
    print(f"Output type: {output_details[0]['dtype']}")
    
    # Load and preprocess image
    print(f"\nLoading image: {image_path}")
    input_type = input_details[0]['dtype']
    input_data = load_and_preprocess_image(image_path, input_type=input_type)
    
    if input_data is None:
        return
    
    # Run inference
    interpreter.set_tensor(input_details[0]['index'], input_data)
    interpreter.invoke()
    
    # Get output
    output_data = interpreter.get_tensor(output_details[0]['index'])
    
    # Get predicted class and confidence
    predicted_class_idx = np.argmax(output_data[0])
    confidence = output_data[0][predicted_class_idx]
    
    # Load labels
    labels_path = pathlib.Path(__file__).parent / "models" / "labels.txt"
    if labels_path.exists():
        with open(labels_path, 'r') as f:
            labels = [line.strip() for line in f.readlines()]
        predicted_label = labels[predicted_class_idx] if predicted_class_idx < len(labels) else f"Class {predicted_class_idx}"
    else:
        predicted_label = f"Class {predicted_class_idx}"
    
    print("\n" + "=" * 60)
    print("PREDICTION RESULTS")
    print("=" * 60)
    print(f"Image: {pathlib.Path(image_path).name}")
    print(f"Prediction: {predicted_label}")
    print(f"Confidence: {confidence:.2%}")
    print(f"All scores: {output_data[0]}")
    print("=" * 60)
    
    return predicted_label, confidence

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_model.py <path_to_image>")
        print("\nExample:")
        print("  python test_model.py data/ticket_ds/test/ticket/20230320_105205.jpg")
        sys.exit(1)
    
    # Paths
    image_path = sys.argv[1]
    model_path = pathlib.Path(__file__).parent / "models" / "ticket_classifier.tflite"
    
    # Check if model exists
    if not model_path.exists():
        print(f"Error: Model not found at {model_path}")
        print("Please train the model first using: python train_ticket_classifier.py")
        sys.exit(1)
    
    # Check if image exists
    if not pathlib.Path(image_path).exists():
        print(f"Error: Image not found at {image_path}")
        sys.exit(1)
    
    # Run prediction
    predict_ticket(model_path, image_path)

if __name__ == "__main__":
    main()
