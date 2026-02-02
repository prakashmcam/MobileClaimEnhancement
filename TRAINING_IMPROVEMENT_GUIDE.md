# Model Training Improvement Guide

## Current Issue
Ticket images are being classified as "not-ticket" - the model hasn't learned to distinguish between classes properly.

## Root Causes

### 1. **Dataset Too Small** ⚠️ CRITICAL
**Current:**
- Train: 10 tickets + 4 not-tickets = **14 total**
- Validation: 12 tickets + 4 not-tickets = **16 total**

**Problem:** Deep learning models need hundreds of examples to learn effectively.

**Minimum Recommended:**
- **At least 100+ images per class** (200+ total)
- **Ideal: 500+ images per class** (1000+ total)

### 2. Class Imbalance
- Ticket images: 10 training samples
- Not-ticket images: 4 training samples
- Ratio: 2.5:1 (acceptable, but dataset is too small overall)

### 3. Model Configuration
- Current epochs: 50 (updated)
- Learning rate: 0.0001 (updated)
- Data augmentation: Only during training, not enough variety

## Solutions (In Order of Impact)

### Solution 1: Add More Training Data 🎯 **HIGHEST PRIORITY**

#### A. Collect More Images
**Ticket Images (need 90+ more):**
- Take photos of different tickets: parking, movie, train, event, receipts
- Different angles (straight, tilted 15-30 degrees)
- Different lighting (bright, dim, natural, artificial)
- Different backgrounds
- Different ticket types and formats
- Crumpled or slightly damaged tickets

**Not-Ticket Images (need 96+ more):**
- Random objects: books, phones, keyboards, mice
- Documents: letters, forms, printouts (but not receipts)
- Furniture, walls, outdoor scenes
- Hands, faces (if privacy-safe)
- Food items, packages
- Any non-ticket items

#### B. Quick Collection Strategy
```bash
# Create directories for new images
mkdir -p data/ticket_ds_new/train/ticket
mkdir -p data/ticket_ds_new/train/not-ticket
mkdir -p data/ticket_ds_new/validation/ticket
mkdir -p data/ticket_ds_new/validation/not-ticket

# Take photos with phone/camera and transfer to these folders
# Aim for at least:
# - 80 more ticket images → 64 to train, 16 to validation
# - 80 more not-ticket images → 64 to train, 16 to validation
```

#### C. Data Augmentation (Temporary Fix)
If you can't get more images immediately, increase augmentation:

**Edit train_ticket_classifier.py - increase augmentation:**
```python
# Replace existing data_augmentation with:
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomFlip("vertical"),
    layers.RandomRotation(0.2),  # Increased from 0.1
    layers.RandomZoom(0.2),       # Increased from 0.1
    layers.RandomTranslation(0.1, 0.1),  # NEW: shift images
    layers.RandomContrast(0.2),   # NEW: vary brightness
])
```

### Solution 2: Improve Training Configuration ✅ **ALREADY DONE**

**Changes Made:**
- ✅ Increased epochs: 20 → 50
- ✅ Reduced learning rate: 0.001 → 0.0001
- ✅ Fine-tuning already enabled (last 20 layers)

### Solution 3: Verify Data Quality

Run this to check your images:
```bash
cd /Users/prakashmuthaian/Documents/HCL_IDEAS/MobileClaimEnhancement

# Check if images are readable
echo "=== Checking Ticket Images ==="
for img in data/ticket_ds/train/ticket/*; do
    python3 -c "from PIL import Image; Image.open('$img')" 2>&1 | grep -i error && echo "ERROR: $img" || echo "OK: $img"
done

echo "=== Checking Not-Ticket Images ==="
for img in data/ticket_ds/train/not-ticket/*; do
    python3 -c "from PIL import Image; Image.open('$img')" 2>&1 | grep -i error && echo "ERROR: $img" || echo "OK: $img"
done
```

### Solution 4: Retrain with Improvements

Once you have more data (or better augmentation):

```bash
cd /Users/prakashmuthaian/Documents/HCL_IDEAS/MobileClaimEnhancement

# Activate virtual environment
source venv/bin/activate

# Retrain (this will take ~15-30 minutes with 50 epochs)
python train_ticket_classifier.py

# After training completes, create inference model
python create_inference_model.py

# Test the model
python test_model.py data/sample_data/Image1.jpeg
python test_model.py data/ticket_ds/test/ticket/20230320_105055.jpg
```

### Solution 5: Advanced - Add Class Weights

If you can't balance the dataset, add class weights to the training:

**Edit train_ticket_classifier.py - add after model.compile():**
```python
# Calculate class weights
from sklearn.utils.class_weight import compute_class_weight
import numpy as np

# Get all labels from training data
train_labels = np.concatenate([y for x, y in train_ds], axis=0)
class_labels = np.argmax(train_labels, axis=1)

class_weights = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(class_labels),
    y=class_labels
)
class_weight_dict = dict(enumerate(class_weights))
print(f"Class weights: {class_weight_dict}")

# Then in model.fit(), add:
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    callbacks=callbacks,
    class_weight=class_weight_dict,  # ADD THIS
    verbose=1
)
```

## Expected Results After Improvements

### With Current Small Dataset (14 images):
- Accuracy: 50-60% (random guessing)
- **Cannot reliably classify**

### With 100+ Images Per Class:
- Training accuracy: 85-95%
- Validation accuracy: 80-90%
- Real-world: 75-85%
- **Reliable for basic classification**

### With 500+ Images Per Class:
- Training accuracy: 95-99%
- Validation accuracy: 90-95%
- Real-world: 85-95%
- **Production-ready**

## Quick Action Plan

**Immediate (Today):**
1. ✅ Training configuration improved (epochs, learning rate)
2. 🔲 Collect 20 more ticket images from around your house/office
3. 🔲 Collect 20 more not-ticket images (random objects)
4. 🔲 Add them to train folders

**Short-term (This Week):**
1. 🔲 Collect 80+ ticket images total
2. 🔲 Collect 80+ not-ticket images total
3. 🔲 Retrain model
4. 🔲 Test and verify improvement

**Medium-term (Next 2 Weeks):**
1. 🔲 Collect 200+ images per class
2. 🔲 Implement advanced augmentation
3. 🔲 Add class weights if needed
4. 🔲 Final model training

## How to Add New Images

### Step 1: Take Photos
- Use your phone camera
- Well-lit, clear focus
- Variety of angles and conditions
- Save as JPG

### Step 2: Transfer and Organize
```bash
# From your phone, transfer images to computer
# Then organize:

# For ticket images:
# Put 80% in train, 20% in validation
cp new_ticket_*.jpg data/ticket_ds/train/ticket/
cp new_ticket_val_*.jpg data/ticket_ds/validation/ticket/

# For not-ticket images:
cp new_other_*.jpg data/ticket_ds/train/not-ticket/
cp new_other_val_*.jpg data/ticket_ds/validation/not-ticket/
```

### Step 3: Verify
```bash
# Check counts
echo "Train tickets: $(ls data/ticket_ds/train/ticket/*.{jpg,jpeg,png,JPG} 2>/dev/null | wc -l)"
echo "Train not-tickets: $(ls data/ticket_ds/train/not-ticket/*.{jpg,jpeg,png,JPG} 2>/dev/null | wc -l)"
echo "Val tickets: $(ls data/ticket_ds/validation/ticket/*.{jpg,jpeg,png,JPG} 2>/dev/null | wc -l)"
echo "Val not-tickets: $(ls data/ticket_ds/validation/not-ticket/*.{jpg,jpeg,png,JPG} 2>/dev/null | wc -l)"
```

### Step 4: Retrain
```bash
source venv/bin/activate
python train_ticket_classifier.py
python create_inference_model.py
```

## Monitoring Training Progress

Look for these signs of good training:

**Good Signs:**
- ✅ Training accuracy increases each epoch
- ✅ Validation accuracy tracks training accuracy
- ✅ Loss decreases steadily
- ✅ Validation loss doesn't increase drastically

**Bad Signs:**
- ❌ Validation accuracy stuck at 50% (random guessing)
- ❌ Training accuracy 99% but validation 50% (overfitting - need more data)
- ❌ Both accuracies stuck at 50% (model not learning - need more data or better features)
- ❌ Validation loss increases while training loss decreases (overfitting)

## Alternative: Use Pre-trained Model

If collecting data is difficult, consider using a pre-trained ticket detection model from:
- TensorFlow Hub
- Hugging Face
- Pre-trained on ImageNet and fine-tuned for document detection

## Summary

**The #1 Issue:** Dataset is too small (14 images vs. needed 200+)

**The #1 Solution:** Collect more training images

**Quick Fix Applied:** ✅ Improved training parameters (epochs, learning rate)

**Next Step:** Add at least 40 more images (20 per class) and retrain

**Goal:** Get to 100+ images per class for reliable classification

---

**Current Status:**
- Dataset: 14 train / 16 val images ❌ TOO SMALL
- Model config: ✅ Improved
- Expected accuracy: ~50-60% (not reliable)

**Target Status:**
- Dataset: 200+ train / 50+ val images ✅ ADEQUATE
- Model config: ✅ Optimized
- Expected accuracy: ~80-90% (reliable)
