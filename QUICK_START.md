# 🚀 Quick Start Guide

## Mobile Claims Image Quality Validation System

This guide will help you get the complete system up and running in minutes.

---

## ✅ Prerequisites Check

Before starting, ensure you have:
- ✅ Node.js 18+ installed (`node --version`)
- ✅ npm installed (`npm --version`)
- ✅ Expo CLI installed (`npm install -g expo-cli`)
- ✅ iOS Simulator (Mac) or Android Emulator installed

---

## 📦 Step 1: Install Dependencies

### Backend Server
```bash
cd MobileEnhancementServer
npm install
```

### Mobile App
```bash
cd MobileEnhancementApp
npm install
```

---

## 🖥️ Step 2: Start Backend Server

```bash
cd MobileEnhancementServer
npm start
```

You should see:
```
==================================================
Mobile Enhancement Server
==================================================
Server running on port 3000
Health check: http://localhost:3000/health
API endpoint: http://localhost:3000/api/validate-image
==================================================
```

**Test the server:**
```bash
curl http://localhost:3000/health
```

**Keep this terminal running!**

---

## 📱 Step 3: Start Mobile App

Open a **NEW terminal** and run:

```bash
cd MobileEnhancementApp
npm start
```

This will start the Expo development server and show a QR code.

### Run on iOS Simulator (Mac only)
Press `i` in the Expo terminal

### Run on Android Emulator
1. Start Android Emulator first
2. Press `a` in the Expo terminal

### Run on Physical Device
1. Install "Expo Go" app from App Store or Play Store
2. Scan the QR code shown in terminal
3. App will open in Expo Go

---

## 🎯 Step 4: Test the App

1. **Take a Picture:**
   - Tap "Take Picture" button
   - Allow camera permission
   - Take a photo

2. **Or Pick from Gallery:**
   - Tap "Pick from Gallery"
   - Allow gallery permission
   - Select an image

3. **Validate Image:**
   - Tap "Validate Image" button
   - Wait for processing (2-3 seconds)
   - View quality score and metrics

4. **Review Results:**
   - ✅ Green = Valid image
   - ❌ Red = Invalid image
   - Check quality score (0-100)
   - Review detailed metrics
   - Read any issues detected

---

## ⚙️ Configuration for Physical Devices

If using a physical device, update the API URL:

### Find Your Computer's IP Address

**Mac/Linux:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

**Windows:**
```bash
ipconfig
```

Look for your local IP (usually starts with 192.168.x.x)

### Update App Configuration

Edit `MobileEnhancementApp/App.js`:

```javascript
// Replace localhost with your computer's IP
const API_URL = 'http://192.168.1.XXX:3000/api/validate-image';
```

**Important:** Your phone and computer must be on the same WiFi network!

---

## 🧪 Testing the Backend Directly

### Test with cURL

```bash
# Health check
curl http://localhost:3000/health

# Test with an image (replace with your image path)
curl -X POST http://localhost:3000/api/validate-image \
  -F "image=@/path/to/your/image.jpg"
```

### Test with the provided test script

```bash
cd MobileEnhancementServer
npm test
```

---

## 📊 Understanding the Results

### Quality Score
- **80-100:** Excellent quality ✅
- **60-79:** Good quality ✅ (passes validation)
- **40-59:** Marginal quality ❌ (fails validation)
- **0-39:** Poor quality ❌ (fails validation)

### Metrics Explained

**Sharpness (threshold: ≥ 100)**
- Measures focus and edge clarity
- Higher = sharper image
- Low values = out of focus

**Blur Score (threshold: ≥ 50)**
- Detects motion or focus blur
- Higher = less blur
- Low values = image is blurry

**Brightness (range: 30-225)**
- Average light level
- Too low = image too dark
- Too high = overexposed/washed out

**Contrast (threshold: ≥ 20)**
- Measures detail visibility
- Higher = better detail
- Low values = flat, unclear image

---

## 🔧 Troubleshooting

### Backend won't start

**Problem:** Port already in use
```bash
# Change port
PORT=3001 npm start
```

**Problem:** TensorFlow errors
```bash
# Rebuild native dependencies
npm rebuild @tensorflow/tfjs-node --build-from-source
```

### Mobile app can't connect to server

**Problem:** "Network error" or timeout

✅ **Solutions:**
1. Verify backend is running: `curl http://localhost:3000/health`
2. Check API_URL in App.js
3. For Android emulator, use `http://10.0.2.2:3000/api/validate-image`
4. For iOS simulator, use `http://localhost:3000/api/validate-image`
5. For physical device, use your computer's IP address
6. Ensure firewall allows connections on port 3000

### Camera not working

**iOS:**
- Delete app and reinstall
- Allow permissions when prompted

**Android:**
- Settings > Apps > Permissions > Allow Camera and Storage

**Simulator/Emulator:**
- iOS Simulator camera functionality is limited
- Android Emulator may require virtual camera setup

### Expo/React Native issues

```bash
# Clear cache
cd MobileEnhancementApp
rm -rf node_modules
npm install
expo start -c
```

---

## 📱 Development Tips

### Backend Development

```bash
# Auto-reload on code changes
npm run dev

# View logs
# Server logs are shown in terminal

# Test specific image
curl -X POST http://localhost:3000/api/validate-image \
  -F "image=@test.jpg"
```

### Mobile App Development

```bash
# Clear Expo cache
expo start -c

# Reset bundler
expo start --clear

# View logs
# Use Expo Developer Tools in browser
```

---

## 🎨 Customizing Validation Thresholds

Edit `MobileEnhancementServer/services/imageValidator.js`:

```javascript
this.thresholds = {
  minSharpness: 100,        // Adjust for stricter/looser focus
  minBlurScore: 50,         // Adjust blur tolerance
  minBrightness: 30,        // Minimum acceptable brightness
  maxBrightness: 225,       // Maximum acceptable brightness
  minContrast: 20,          // Minimum contrast
  minQualityScore: 60       // Overall pass/fail threshold
};
```

Restart server after changes.

---

## 🚀 Next Steps

### For Development
- [ ] Test with various image types (blurry, dark, bright, etc.)
- [ ] Adjust thresholds based on your requirements
- [ ] Add custom validation rules
- [ ] Implement image storage/history

### For Production
- [ ] Deploy backend to Azure Container Apps
- [ ] Build standalone mobile apps
- [ ] Add authentication
- [ ] Implement Azure Service Bus integration
- [ ] Add monitoring and logging
- [ ] Set up CI/CD pipeline

---

## 📚 Documentation

- **Main README:** [../README.md](../README.md)
- **Mobile App:** [../MobileEnhancementApp/README.md](../MobileEnhancementApp/README.md)
- **Backend Server:** [../MobileEnhancementServer/README.md](../MobileEnhancementServer/README.md)
- **Architecture:** [../docs/Architecture.md](../docs/Architecture.md)

---

## ✨ You're All Set!

Your Mobile Claims Image Quality Validation system is ready to use.

**Happy Testing! 🎉**
