# Mobile Enhancement App

React Native mobile application for capturing and validating claim images using AI-powered quality detection.

## Features

- 📸 Take photos using device camera
- 🖼️ Pick images from gallery
- ✅ Real-time image quality validation
- 📊 Detailed quality metrics and scores
- 🎨 Beautiful Material Design UI

## Prerequisites

- Node.js 18+ and npm
- Expo CLI: `npm install -g expo-cli`
- For iOS: Xcode and iOS Simulator
- For Android: Android Studio and Android Emulator
- Backend server running (see MobileEnhancementServer)

## Installation

```bash
cd MobileEnhancementApp
npm install
```

## Configuration

Update the API URL in `App.js` to point to your backend server:

```javascript
const API_URL = Platform.OS === 'android' 
  ? 'http://10.0.2.2:3000/api/validate-image'  // Android emulator
  : 'http://localhost:3000/api/validate-image'; // iOS simulator
```

For physical devices, use your computer's IP address:
```javascript
const API_URL = 'http://192.168.1.XXX:3000/api/validate-image';
```

## Running the App

### Start Expo Dev Server
```bash
npm start
```

### Run on iOS Simulator
```bash
npm run ios
```

### Run on Android Emulator
```bash
npm run android
```

### Run on Physical Device
1. Install Expo Go app from App Store or Play Store
2. Scan the QR code from the terminal
3. Grant camera and photo permissions when prompted

## Permissions

The app requires the following permissions:
- **Camera**: To take photos of claim documents
- **Photo Library**: To select existing images

Permissions are requested at runtime when needed.

## Usage

1. **Take Picture**: Tap "Take Picture" to open the camera and capture a new image
2. **Pick from Gallery**: Tap "Pick from Gallery" to select an existing image
3. **Validate**: Once an image is selected, tap "Validate Image" to check quality
4. **View Results**: See quality score, metrics, and any issues detected
5. **Clear**: Tap "Clear" to start over with a new image

## Quality Metrics

The app displays the following quality metrics:
- **Quality Score**: Overall score from 0-100
- **Sharpness**: Focus and edge clarity
- **Blur Score**: Motion or focus blur detection
- **Brightness**: Lighting level assessment
- **Contrast**: Visual detail and clarity

## Troubleshooting

### Cannot connect to server
- Ensure backend server is running on port 3000
- Check firewall settings
- Verify API_URL matches your server address
- For Android emulator, use `10.0.2.2` instead of `localhost`

### Camera not working
- Check app permissions in device settings
- Ensure physical device has a working camera
- iOS Simulator camera is limited

### Build errors
```bash
# Clear cache and reinstall
rm -rf node_modules
npm install
expo start -c
```

## Technologies

- **React Native**: Cross-platform mobile framework
- **Expo**: Development platform and tools
- **React Native Paper**: Material Design components
- **Expo Camera**: Camera access
- **Expo Image Picker**: Gallery access
- **Axios**: HTTP client

## Project Structure

```
MobileEnhancementApp/
├── App.js              # Main application component
├── app.json            # Expo configuration
├── package.json        # Dependencies
├── babel.config.js     # Babel configuration
└── assets/             # App icons and images
```

## Support

For issues or questions, please refer to:
- [Expo Documentation](https://docs.expo.dev/)
- [React Native Documentation](https://reactnative.dev/)
