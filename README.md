# MobileClaimEnhancement

AI-powered mobile claims image quality validation system using React Native and TensorFlow.

## Solution Highlights
- **Problem Details/Current Challenges:** Mobile claim tickets are uploaded without image validation, risking poor or unreadable images that slow or derail claim processing.
- **Solution Features:** AI-powered image quality assessment using TensorFlow (blur, brightness, resolution) with automated pass/fail and reason codes.
- **Products/Process Impacted:** Sites using Mobile Claims features and downstream claims processing workflows.
- **Value of Solution:** Ensures claim accuracy, reduces processing delays and rework, improves adjudication speed and customer experience.
- **Current Status:** ✅ **Implementation Complete** - React Native app and TensorFlow backend service ready for deployment.

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Expo CLI: `npm install -g expo-cli`
- iOS Simulator (Mac) or Android Emulator

### 1. Start Backend Server
```bash
cd MobileEnhancementServer
npm install
npm start
```

Server runs on `http://localhost:3000`

### 2. Start Mobile App
```bash
cd MobileEnhancementApp
npm install
npm start
```

Then press:
- `i` for iOS Simulator
- `a` for Android Emulator
- Scan QR code for physical device (Expo Go app required)

## 📱 Application Components

### Mobile App (`MobileEnhancementApp/`)
React Native application with:
- 📸 Camera integration for taking photos
- 🖼️ Gallery picker for selecting existing images
- ✅ Real-time image quality validation
- 📊 Detailed quality metrics display
- 🎨 Material Design UI (React Native Paper)

[See detailed documentation →](MobileEnhancementApp/README.md)

### Backend Service (`MobileEnhancementServer/`)
Node.js/Express API with:
- 🤖 TensorFlow.js for image analysis
- 🔍 Multiple quality metrics (sharpness, blur, brightness, contrast)
- ✅ Automated validation with scoring (0-100)
- 📝 Comprehensive validation reasons
- 🚀 Fast processing (150-300ms per image)

[See detailed documentation →](MobileEnhancementServer/README.md)

## 🏗️ Architecture

### Current Implementation
- **Mobile App (React Native/Expo):** User interface for image capture and validation
- **Backend API (Node.js/Express):** TensorFlow-powered validation service
- **Image Processing (TensorFlow.js):** AI model for quality assessment

### Azure Cloud Architecture (Future Deployment)
- **Diagram:** See [.azure/architecture.copilotmd](.azure/architecture.copilotmd) (use a Mermaid preview extension in VS Code to render).
- **Details:** Full architecture documentation in [docs/Architecture.md](docs/Architecture.md).

**Planned Azure Components:**
- **MobileClaims API (App Service):** API gateway and orchestration
- **Image Quality AI (Container App):** TensorFlow service (current backend)
- **Claims Integrator (Function App):** Event-driven claim processing
- **Azure Storage, Service Bus, SQL, Key Vault, App Insights**

## 🎯 Features

### Image Quality Validation
The TensorFlow model validates images using multiple metrics:

| Metric | What It Measures | Threshold |
|--------|-----------------|-----------|
| **Sharpness** | Edge clarity and focus | ≥ 100 |
| **Blur Score** | Motion or focus blur | ≥ 50 |
| **Brightness** | Lighting level | 30-225 |
| **Contrast** | Detail visibility | ≥ 20 |

**Quality Score:** Weighted combination (0-100)
- ≥ 80: Excellent
- 60-79: Good (passes)
- 40-59: Marginal (fails)
- < 40: Poor (fails)

### Mobile App Features
- ✅ Take pictures with device camera
- ✅ Select images from gallery
- ✅ Real-time validation with backend
- ✅ Visual quality score display
- ✅ Detailed metrics breakdown
- ✅ Issue detection with recommendations
- ✅ Image preview and management

## 📖 Usage

1. **Launch App:** Start the mobile app on simulator or device
2. **Capture/Select:** Take a photo or choose from gallery
3. **Validate:** Tap "Validate Image" to analyze quality
4. **Review Results:** View score, metrics, and any issues
5. **Retake if Needed:** Follow recommendations for better images

### Example Results

**Valid Image:**
```json
{
  "isValid": true,
  "qualityScore": 85.5,
  "metrics": {
    "sharpness": 125.43,
    "blurScore": 68.21,
    "brightness": 128.5,
    "contrast": 45.2
  },
  "message": "Image quality is acceptable for claim processing"
}
```

**Invalid Image:**
```json
{
  "isValid": false,
  "qualityScore": 45.2,
  "reasons": [
    "Image is not sharp enough - may be out of focus",
    "Image appears blurred - please retake with steady hand"
  ],
  "message": "Image quality is marginal - consider retaking for better results"
}
```

## 🧪 Testing

### Test Backend API
```bash
cd MobileEnhancementServer

# Health check
curl http://localhost:3000/health

# Run test suite
npm test
```

### Test Mobile App
1. Start backend server first
2. Launch mobile app
3. Use test images or take new photos
4. Verify validation results

## 🔧 Configuration

### Backend Server
Edit `MobileEnhancementServer/.env`:
```env
PORT=3000
NODE_ENV=development
```

### Mobile App
Edit `MobileEnhancementApp/App.js` - Update API URL:
```javascript
// For iOS Simulator
const API_URL = 'http://localhost:3000/api/validate-image';

// For Android Emulator
const API_URL = 'http://10.0.2.2:3000/api/validate-image';

// For Physical Device (use your computer's IP)
const API_URL = 'http://192.168.1.XXX:3000/api/validate-image';
```

## 📁 Project Structure

```
MobileClaimEnhancement/
├── MobileEnhancementApp/          # React Native mobile app
│   ├── App.js                     # Main app component
│   ├── package.json               # App dependencies
│   ├── app.json                   # Expo configuration
│   └── README.md                  # App documentation
│
├── MobileEnhancementServer/       # Node.js backend service
│   ├── server.js                  # Express server
│   ├── services/
│   │   └── imageValidator.js      # TensorFlow validation
│   ├── package.json               # Server dependencies
│   ├── test-validation.js         # Test script
│   └── README.md                  # Server documentation
│
├── docs/
│   └── Architecture.md            # Architecture documentation
├── .azure/
│   └── architecture.copilotmd     # Azure architecture diagram
└── README.md                      # This file
```

## 🚀 Deployment

### Backend to Azure
The backend can be deployed to:
- Azure App Service
- Azure Container Apps (recommended for TensorFlow)
- Azure Kubernetes Service (AKS)

See [docs/Architecture.md](docs/Architecture.md) for full deployment strategy.

### Mobile App Distribution
- **Development:** Expo Go app
- **Production:** Build standalone apps with `expo build`
- **Distribution:** App Store, Google Play, or Enterprise deployment

## 🛠️ Technologies

### Mobile App
- React Native 0.73
- Expo 50
- React Native Paper (Material Design)
- Expo Camera & Image Picker
- Axios (HTTP client)

### Backend
- Node.js 18+
- Express 4
- TensorFlow.js (Node bindings)
- Sharp (image processing)
- Multer (file uploads)

## 🔐 Security Considerations

### Current Implementation
- File size limits (10MB)
- File type validation (JPEG, PNG only)
- Automatic file cleanup
- CORS configuration

### Production Recommendations
- Add authentication (JWT, OAuth)
- Implement rate limiting
- Use HTTPS/TLS
- Add request validation
- Configure firewall rules
- Enable Azure security features

## 📊 Performance

- **Image Processing:** 150-300ms per image
- **Image Resize:** Automatic resize to 800px max
- **Memory Management:** Proper tensor disposal
- **Concurrent Requests:** Supported via async processing

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Node version (must be 18+)
node --version

# Rebuild TensorFlow
cd MobileEnhancementServer
npm rebuild @tensorflow/tfjs-node --build-from-source
```

### Mobile app can't connect
- Verify backend is running: `curl http://localhost:3000/health`
- Check API_URL in App.js matches your setup
- For Android emulator, use `10.0.2.2` not `localhost`
- Check firewall settings

### Camera permissions denied
- iOS: Delete app and reinstall, allow permissions
- Android: Check Settings > Apps > Permissions

## 📝 Next Steps

### Immediate
- ✅ Mobile app implementation
- ✅ Backend API with TensorFlow
- ✅ Image quality validation
- ✅ Documentation

### Future Enhancements
- [ ] Deploy backend to Azure Container Apps
- [ ] Integrate with Azure Service Bus for event-driven processing
- [ ] Add Azure Blob Storage for image persistence
- [ ] Implement Azure Key Vault for secrets
- [ ] Add Application Insights monitoring
- [ ] Build CI/CD pipeline
- [ ] Add user authentication
- [ ] Implement offline support
- [ ] Add image history/gallery
- [ ] Support multiple languages

## 📄 License

This is a proprietary solution for HCL IDEAS Mobile Claims Enhancement.

## 👥 Support

For questions or issues:
- Mobile App: See [MobileEnhancementApp/README.md](MobileEnhancementApp/README.md)
- Backend: See [MobileEnhancementServer/README.md](MobileEnhancementServer/README.md)
- Architecture: See [docs/Architecture.md](docs/Architecture.md)
