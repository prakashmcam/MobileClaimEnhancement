# Mobile Enhancement Server

Backend API service for AI-powered image quality validation using TensorFlow.js

## Features

- 🤖 TensorFlow-powered image analysis
- 📊 Multiple quality metrics (sharpness, blur, brightness, contrast)
- ✅ Automated pass/fail validation
- 🔍 Detailed quality scoring (0-100)
- 🚀 Fast processing with async operations
- 📝 Comprehensive logging

## Prerequisites

- Node.js 18+ (required for TensorFlow.js)
- npm or yarn

## Installation

```bash
cd MobileEnhancementServer
npm install
```

## Configuration

Create or edit `.env` file:

```env
PORT=3000
NODE_ENV=development
```

## Running the Server

### Development mode (with auto-reload)
```bash
npm run dev
```

### Production mode
```bash
npm start
```

The server will start on `http://localhost:3000`

## API Endpoints

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "ok",
  "service": "Mobile Enhancement Server",
  "timestamp": "2026-01-28T10:30:00.000Z"
}
```

### Validate Image
```http
POST /api/validate-image
Content-Type: multipart/form-data

Body: 
  image: [binary file]
```

**Response (Success):**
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
  "reasons": [],
  "message": "Image quality is acceptable for claim processing",
  "imageInfo": {
    "width": 1920,
    "height": 1080,
    "format": "jpeg",
    "size": "245.67 KB"
  },
  "processingTime": "234ms",
  "timestamp": "2026-01-28T10:30:00.000Z"
}
```

**Response (Invalid Image):**
```json
{
  "isValid": false,
  "qualityScore": 45.2,
  "metrics": {
    "sharpness": 65.1,
    "blurScore": 32.8,
    "brightness": 45.3,
    "contrast": 15.2
  },
  "reasons": [
    "Image is not sharp enough - may be out of focus",
    "Image appears blurred - please retake with steady hand",
    "Image is too dark - increase lighting"
  ],
  "message": "Image quality is marginal - consider retaking for better results",
  "imageInfo": {
    "width": 800,
    "height": 600,
    "format": "jpeg",
    "size": "89.23 KB"
  },
  "processingTime": "187ms",
  "timestamp": "2026-01-28T10:30:00.000Z"
}
```

## Quality Validation Criteria

### Metrics Explained

1. **Sharpness** (Laplacian Variance)
   - Measures edge clarity and focus
   - Threshold: ≥ 100
   - Higher = sharper image

2. **Blur Score** (Gradient Magnitude)
   - Detects motion blur or focus issues
   - Threshold: ≥ 50
   - Higher = less blur

3. **Brightness**
   - Average pixel intensity
   - Range: 30-225 (optimal)
   - Too low = dark, Too high = overexposed

4. **Contrast** (Standard Deviation)
   - Measures detail visibility
   - Threshold: ≥ 20
   - Higher = better detail

### Quality Score Calculation

Overall score (0-100) is weighted as follows:
- Sharpness: 30%
- Blur Score: 30%
- Brightness: 20%
- Contrast: 20%

**Thresholds:**
- ≥ 80: Excellent quality
- 60-79: Good quality (passes validation)
- 40-59: Marginal quality (fails validation)
- < 40: Poor quality (fails validation)

## Testing

### Test with cURL

```bash
# Health check
curl http://localhost:3000/health

# Validate image
curl -X POST http://localhost:3000/api/validate-image \
  -F "image=@/path/to/test-image.jpg"
```

### Test with Postman

1. Create POST request to `http://localhost:3000/api/validate-image`
2. Set Body type to `form-data`
3. Add key `image` with type `File`
4. Select an image file
5. Send request

## File Upload Limits

- **Maximum file size**: 10 MB
- **Allowed formats**: JPEG, JPG, PNG
- Files are automatically deleted after processing

## Error Handling

### Common Errors

**400 Bad Request**
```json
{
  "error": "No image file provided",
  "message": "Please upload an image file"
}
```

**400 File Too Large**
```json
{
  "error": "File too large",
  "message": "Image size must be less than 10MB"
}
```

**500 Internal Server Error**
```json
{
  "error": "Image validation failed",
  "message": "Failed to process image: [error details]"
}
```

## Performance

- Typical processing time: 150-300ms per image
- Images are automatically resized to max 800px for faster processing
- TensorFlow operations use optimized native bindings

## Architecture

```
MobileEnhancementServer/
├── server.js                    # Express server setup
├── services/
│   └── imageValidator.js        # TensorFlow validation logic
├── uploads/                     # Temporary upload directory
├── package.json
├── .env
└── .gitignore
```

## TensorFlow Operations

The validator uses the following TensorFlow operations:

1. **Laplacian Convolution**: Edge detection for sharpness
2. **Sobel Filters**: Gradient detection for blur analysis
3. **Tensor Statistics**: Mean, variance, standard deviation

All tensors are properly disposed to prevent memory leaks.

## Customization

### Adjust Quality Thresholds

Edit `services/imageValidator.js`:

```javascript
this.thresholds = {
  minSharpness: 100,        // Increase for stricter focus requirements
  minBlurScore: 50,         // Increase for less blur tolerance
  minBrightness: 30,        // Adjust lighting requirements
  maxBrightness: 225,
  minContrast: 20,          // Adjust detail requirements
  minQualityScore: 60       // Overall pass/fail threshold
};
```

## Troubleshooting

### TensorFlow installation issues

```bash
# Rebuild native dependencies
npm rebuild @tensorflow/tfjs-node --build-from-source
```

### Port already in use

```bash
# Change port in .env file or use:
PORT=3001 npm start
```

### Memory issues with large images

Images are automatically resized to 800px max dimension to prevent memory issues. Adjust in `imageValidator.js` if needed.

## Technologies

- **Express**: Web framework
- **TensorFlow.js (Node)**: AI/ML image processing
- **Sharp**: Fast image processing
- **Multer**: File upload handling
- **CORS**: Cross-origin support

## Production Deployment

### Environment Variables
```env
PORT=3000
NODE_ENV=production
```

### Security Recommendations
- Add rate limiting (e.g., express-rate-limit)
- Implement authentication
- Use HTTPS
- Add request validation
- Configure CORS properly for production domains

### Performance Optimization
- Enable compression middleware
- Use Redis for caching results
- Implement queue system for batch processing
- Add monitoring (e.g., PM2, New Relic)

## Support

For issues or questions, refer to:
- [TensorFlow.js Documentation](https://www.tensorflow.org/js)
- [Express Documentation](https://expressjs.com/)
- [Sharp Documentation](https://sharp.pixelplumbing.com/)
