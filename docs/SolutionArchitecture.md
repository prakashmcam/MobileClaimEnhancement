# Mobile Claim Enhancement - Solution Architecture

## System Overview

The Mobile Claim Enhancement application is a comprehensive solution for validating claim images in real-time using AI-powered quality analysis. The system consists of a mobile application built with React Native/Expo and a Node.js backend service that performs image quality validation.

## Architecture Diagram

```mermaid
graph TB
    subgraph "Mobile Client Layer"
        A[Mobile App<br/>React Native + Expo SDK 54]
        A1[Camera Module<br/>expo-camera]
        A2[Image Picker<br/>expo-image-picker]
        A3[UI Components<br/>react-native-paper]
        A --> A1
        A --> A2
        A --> A3
    end

    subgraph "Network Layer"
        B[HTTP/REST API<br/>Axios Client]
        C[Platform Detection<br/>iOS: localhost<br/>Android: Network IP]
    end

    subgraph "Backend Server Layer"
        D[Express.js Server<br/>Port 3000]
        D1[CORS Middleware]
        D2[Multer File Upload]
        D3[API Routes]
        D --> D1
        D --> D2
        D --> D3
    end

    subgraph "Image Processing Layer"
        E[Image Validator Service]
        E1[Sharp Image Processing<br/>Resize & Optimize]
        E2[Quality Metrics Engine]
        E --> E1
        E --> E2
    end

    subgraph "Quality Analysis Algorithms"
        F1[Sharpness Analysis<br/>Laplacian Operator]
        F2[Blur Detection<br/>Sobel Gradient]
        F3[Brightness Check<br/>Mean Pixel Value]
        F4[Contrast Analysis<br/>Standard Deviation]
        E2 --> F1
        E2 --> F2
        E2 --> F3
        E2 --> F4
    end

    subgraph "Response Layer"
        G[Validation Result]
        G1[Quality Score: 0-100]
        G2[Individual Metrics]
        G3[Issues & Recommendations]
        G4[Processing Time]
        G --> G1
        G --> G2
        G --> G3
        G --> G4
    end

    A -->|Image Upload| B
    B --> C
    C -->|POST /api/validate-image| D
    D -->|Uploaded File| E
    E -->|Analysis Results| G
    G -->|JSON Response| C
    C -->|Display Results| A

    style A fill:#e1f5ff
    style D fill:#ffe1e1
    style E fill:#e1ffe1
    style G fill:#fff4e1
```

## Component Details

### 1. Mobile Client Layer

**Technology Stack:**
- **Framework:** React Native with Expo SDK 54.0
- **Language:** JavaScript (ES6+)
- **UI Library:** React Native Paper 5.12.5
- **HTTP Client:** Axios 1.7.9

**Key Features:**
- Camera integration for real-time image capture
- Gallery image selection
- Image preview and validation
- Real-time feedback on image quality
- Platform-specific API endpoint handling

**Dependencies:**
```json
{
  "expo": "~54.0.0",
  "expo-camera": "~17.0.10",
  "expo-image-picker": "~17.0.10",
  "react": "19.1.0",
  "react-native": "0.81.5",
  "react-native-paper": "^5.12.5",
  "react-native-safe-area-context": "5.6.2",
  "axios": "^1.7.9"
}
```

### 2. Backend Server Layer

**Technology Stack:**
- **Runtime:** Node.js 22.19.0
- **Framework:** Express.js 4.22.1
- **File Upload:** Multer 1.4.5
- **Image Processing:** Sharp 0.33.0

**API Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check endpoint |
| `/api/validate-image` | POST | Image validation endpoint (multipart/form-data) |

**Server Configuration:**
- Port: 3000
- CORS: Enabled for all origins
- File size limit: 10MB
- Allowed formats: JPEG, JPG, PNG
- Network binding: 0.0.0.0 (all interfaces)

### 3. Image Processing Layer

**Image Validator Service:**

The core validation engine performs comprehensive quality analysis using multiple algorithms:

#### Quality Metrics

| Metric | Algorithm | Threshold | Purpose |
|--------|-----------|-----------|---------|
| **Sharpness** | Laplacian Variance | ≥100 | Detects edge clarity and focus quality |
| **Blur Score** | Sobel Gradient Magnitude | ≥50 | Measures image blur level |
| **Brightness** | Mean Pixel Value | 30-225 | Ensures proper exposure |
| **Contrast** | Standard Deviation | ≥20 | Validates tonal range |
| **Overall Quality** | Weighted Score | ≥60/100 | Combined quality assessment |

#### Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as Mobile App
    participant API as Express Server
    participant Multer as File Handler
    participant Sharp as Image Processor
    participant Validator as Quality Validator
    participant FS as File System

    Client->>API: POST /api/validate-image
    API->>Multer: Process multipart upload
    Multer->>FS: Save to ./uploads
    Multer-->>API: File path & metadata
    API->>Sharp: Load & resize image
    Sharp->>Sharp: Convert to grayscale
    Sharp->>Sharp: Extract RGB channels
    Sharp-->>Validator: Processed buffers
    Validator->>Validator: Calculate sharpness
    Validator->>Validator: Calculate blur score
    Validator->>Validator: Calculate brightness
    Validator->>Validator: Calculate contrast
    Validator->>Validator: Compute overall quality
    Validator-->>API: Validation results
    API->>FS: Delete uploaded file
    API-->>Client: JSON response
```

### 4. Quality Analysis Algorithms

#### Sharpness Analysis
- **Method:** Laplacian edge detection operator
- **Formula:** `-4 × center + top + bottom + left + right`
- **Output:** Variance of edge values (higher = sharper)

#### Blur Detection
- **Method:** Sobel gradient magnitude
- **Kernels:** Horizontal and vertical edge detection
- **Output:** Mean gradient magnitude (higher = less blur)

#### Brightness Check
- **Method:** Mean pixel intensity
- **Range:** 0-255 (8-bit grayscale)
- **Validation:** Rejects too dark (<30) or too bright (>225) images

#### Contrast Analysis
- **Method:** Standard deviation of pixel values
- **Purpose:** Ensures sufficient tonal variation
- **Threshold:** Minimum 20 for acceptable contrast

## Data Flow

### Image Upload Flow

1. **Capture/Select:** User captures photo or selects from gallery
2. **Preview:** Image displayed in app with validation button
3. **Upload:** FormData sent to server with multipart/form-data
4. **Processing:** Server receives, validates format, and processes image
5. **Analysis:** Multiple quality metrics calculated in parallel
6. **Scoring:** Overall quality score computed with weighted factors
7. **Response:** JSON result returned with detailed metrics
8. **Display:** App shows validation result with recommendations

### Response Format

```json
{
  "isValid": true,
  "qualityScore": 85.5,
  "metrics": {
    "sharpness": 245.3,
    "blurScore": 78.2,
    "brightness": 128.5,
    "contrast": 45.7
  },
  "issues": [],
  "recommendations": [
    "Image quality is good",
    "All metrics within acceptable range"
  ],
  "processingTime": "234ms",
  "timestamp": "2026-01-29T06:30:00.000Z"
}
```

## Network Configuration

### Platform-Specific Endpoints

- **iOS Simulator:** `http://localhost:3000/api/validate-image`
- **Android Emulator:** `http://192.168.1.152:3000/api/validate-image`
- **Physical Devices:** `http://192.168.1.152:3000/api/validate-image`

The app automatically detects the platform and uses the appropriate endpoint.

## Security & Performance

### Security Measures
- File type validation (JPEG, JPG, PNG only)
- File size limit (10MB maximum)
- Automatic file cleanup after processing
- CORS configuration for controlled access

### Performance Optimizations
- Image resizing to max 800px for faster processing
- Sampling strategy for large images
- Efficient array-based calculations (no TensorFlow overhead)
- Automatic cleanup of tensors and buffers
- Processing time tracking and reporting

## Deployment Architecture

```mermaid
graph LR
    subgraph "Development Environment"
        A1[iOS Simulator]
        A2[Android Emulator]
        A3[Physical Device]
    end

    subgraph "Local Server"
        B[Node.js Server<br/>localhost:3000]
        C[File Storage<br/>./uploads]
    end

    A1 -->|localhost| B
    A2 -->|network IP| B
    A3 -->|network IP| B
    B --> C

    style A1 fill:#e3f2fd
    style A2 fill:#e8f5e9
    style A3 fill:#fff3e0
    style B fill:#ffebee
    style C fill:#f3e5f5
```

## Technology Stack Summary

### Frontend
- React Native 0.81.5
- Expo SDK 54.0
- React 19.1.0
- React Native Paper 5.12.5
- Axios 1.7.9

### Backend
- Node.js 22.19.0
- Express.js 4.22.1
- Sharp 0.33.0
- Multer 1.4.5-lts.2
- CORS 2.8.6

### Development Tools
- Babel 7.25.0
- Expo CLI
- npm 10.9.3

## Future Enhancements

1. **Cloud Deployment:** Migrate to cloud platform (AWS, Azure, GCP)
2. **Machine Learning:** Integrate pre-trained models for object detection
3. **Database:** Store validation history and analytics
4. **Authentication:** Add user authentication and authorization
5. **Batch Processing:** Support multiple image uploads
6. **Real-time Feedback:** Camera preview with live quality indicators
7. **Offline Mode:** Cache results for offline review
8. **Analytics Dashboard:** Web dashboard for claim analysis

## Conclusion

This architecture provides a robust, scalable foundation for mobile claim image validation. The separation of concerns between mobile client, API server, and processing layer ensures maintainability and allows for independent scaling of components as needed.
