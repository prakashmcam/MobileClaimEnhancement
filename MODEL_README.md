# TensorFlow Lite Ticket Classifier

This directory contains a TensorFlow Lite model for classifying images as "ticket" or "not ticket".

## Training the Model

The model uses a MobileNetV2 architecture optimized for mobile deployment with transfer learning.

### Prerequisites

- Python 3.11 (recommended for TensorFlow compatibility)
- Virtual environment

### Setup

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install tensorflow numpy pillow matplotlib
```

### Train the Model

```bash
python train_ticket_classifier.py
```

This will:
1. Load the dataset from `data/ticket_ds/`
2. Train a MobileNetV2-based model with data augmentation
3. Fine-tune the model for better accuracy
4. Convert to TensorFlow Lite format with INT8 quantization
5. Save the model to `models/ticket_classifier.tflite`

### Model Output

After training, you'll find:
- `models/ticket_classifier.tflite` - Optimized TFLite model (~4MB)
- `models/ticket_classifier.h5` - Full Keras model
- `models/labels.txt` - Class labels

## Using the Model

### Test Inference

```bash
python test_model.py path/to/image.jpg
```

### Integration with Mobile App

1. Copy `models/ticket_classifier.tflite` to your mobile app
2. Use TensorFlow Lite SDK for your platform:
   - **iOS**: TensorFlowLiteSwift
   - **Android**: org.tensorflow:tensorflow-lite
   - **React Native**: @tensorflow/tfjs-react-native

### Model Specifications

- **Input**: RGB image, 224x224 pixels, UINT8
- **Output**: Single value (0-255), threshold at 127
  - < 127: Not a ticket
  - ≥ 127: Ticket
- **Size**: ~4MB (quantized)
- **Architecture**: MobileNetV2 + custom classifier head

## Dataset Structure

```
data/ticket_ds/
├── train/
│   └── ticket/        # Training images
├── validation/
│   └── ticket/        # Validation images
└── test/
    └── ticket/        # Test images
```

## Model Performance

The model is evaluated on:
- Accuracy
- Precision
- Recall
- F1-Score

Check the training output for detailed metrics.

## Next Steps

1. Collect more training data for better accuracy
2. Add negative examples (non-ticket images) in separate folders
3. Tune hyperparameters (epochs, learning rate, batch size)
4. Experiment with different augmentation strategies
