# TensorFlow Lite Model Training - Quick Start

## Overview
This project trains a TensorFlow Lite model for ticket image classification using MobileNetV2 architecture, optimized for mobile and edge devices.

## Files Created

1. **train_ticket_classifier.py** - Main training script
2. **test_model.py** - Single image inference test script
3. **MODEL_README.md** - Detailed documentation
4. **requirements.txt** - Python dependencies

## Quick Start

### 1. Setup Environment

```bash
# Create and activate virtual environment with Python 3.11
python3.11 -m venv venv
source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install tensorflow numpy pillow matplotlib
```

### 2. Train the Model

```bash
python train_ticket_classifier.py
```

This will:
- Load images from `data/ticket_ds/`
- Train using transfer learning with MobileNetV2
- Apply data augmentation
- Fine-tune for better accuracy
- Convert to TensorFlow Lite with INT8 quantization
- Save model to `models/ticket_classifier.tflite`

**Expected output:**
- Training progress with accuracy/loss metrics
- Test set evaluation results
- Model saved at ~4MB size

### 3. Test the Model

Test on a single image:
```bash
python test_model.py data/ticket_ds/test/ticket/20230320_105205.jpg
```

## Dataset Info

Current dataset structure:
- **Train**: 10 images in `data/ticket_ds/train/ticket/`
- **Validation**: 12 images in `data/ticket_ds/validation/ticket/`
- **Test**: 23 images in `data/ticket_ds/test/ticket/`

**Note**: This is a small dataset. For production use, consider:
- Adding 100+ images per class
- Including negative examples (non-ticket images)
- Balancing the dataset

## Model Specifications

- **Architecture**: MobileNetV2 (transfer learning) + custom classifier
- **Input**: 224x224 RGB image, UINT8 format
- **Output**: Single probability value (0-255)
  - < 127: Not a ticket
  - ≥ 127: Ticket detected
- **Size**: ~4MB (INT8 quantized)
- **Optimization**: Optimized for mobile with INT8 quantization

## Integration with Mobile App

### React Native (MobileEnhancementApp)

```javascript
// Install TensorFlow Lite package
npm install @tensorflow/tfjs-react-native

// Use the model
import * as tf from '@tensorflow/tfjs-react-native';

const model = await tf.loadLayersModel(
  bundleResourceIO('ticket_classifier.tflite')
);
```

### iOS (Swift)

```swift
import TensorFlowLite

// Load model
guard let modelPath = Bundle.main.path(
  forResource: "ticket_classifier",
  ofType: "tflite"
) else { return }

let interpreter = try Interpreter(modelPath: modelPath)
```

### Android (Kotlin/Java)

```kotlin
import org.tensorflow.lite.Interpreter

// Load model
val model = loadModelFile("ticket_classifier.tflite")
val interpreter = Interpreter(model)
```

## Next Steps

1. **Improve Dataset**:
   - Collect more ticket images (aim for 100+)
   - Add non-ticket images for binary classification
   - Balance train/val/test splits

2. **Enhance Model**:
   - Increase training epochs if accuracy is low
   - Adjust learning rate
   - Experiment with different augmentation techniques

3. **Deploy to App**:
   - Copy `models/ticket_classifier.tflite` to mobile app assets
   - Implement inference in your mobile application
   - Add preprocessing (resize, normalize) before inference

4. **Monitor Performance**:
   - Track accuracy on real-world images
   - Collect edge cases for retraining
   - Version your models

## Troubleshooting

### Low Accuracy
- Add more training data
- Increase epochs (try 30-50)
- Check data quality

### Model Too Large
- Already using INT8 quantization
- Consider pruning if needed
- MobileNetV2 is already optimized for size

### Installation Issues
- Use Python 3.11 (best TensorFlow compatibility)
- Create fresh virtual environment if issues persist

## Support

For questions or issues:
1. Check [MODEL_README.md](MODEL_README.md) for detailed documentation
2. Review training logs for errors
3. Test with sample images first before deployment
