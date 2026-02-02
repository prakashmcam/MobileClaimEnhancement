const express = require('express');
const multer = require('multer');
const cors = require('cors');
const path = require('path');
const fs = require('fs').promises;
require('dotenv').config();

const imageValidator = require('./services/imageValidator');
const ticketClassifier = require('./services/ticketClassifier');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Configure multer for image upload
const storage = multer.diskStorage({
  destination: async (req, file, cb) => {
    const uploadDir = path.join(__dirname, 'uploads');
    try {
      await fs.mkdir(uploadDir, { recursive: true });
      cb(null, uploadDir);
    } catch (error) {
      cb(error);
    }
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, 'claim-' + uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({
  storage: storage,
  limits: {
    fileSize: 10 * 1024 * 1024, // 10MB max
  },
  fileFilter: (req, file, cb) => {
    const allowedTypes = /jpeg|jpg|png/;
    const extname = allowedTypes.test(path.extname(file.originalname).toLowerCase());
    const mimetype = allowedTypes.test(file.mimetype);

    if (mimetype && extname) {
      return cb(null, true);
    } else {
      cb(new Error('Only JPEG, JPG, and PNG images are allowed'));
    }
  }
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    service: 'Mobile Enhancement Server',
    timestamp: new Date().toISOString()
  });
});

// Image validation endpoint
app.post('/api/validate-image', upload.single('image'), async (req, res) => {
  const startTime = Date.now();
  
  try {
    if (!req.file) {
      return res.status(400).json({
        error: 'No image file provided',
        message: 'Please upload an image file'
      });
    }

    console.log(`Processing image: ${req.file.filename}`);

    // Validate image quality using TensorFlow
    const validationResult = await imageValidator.validateImage(req.file.path);

    // Clean up uploaded file
    try {
      await fs.unlink(req.file.path);
    } catch (cleanupError) {
      console.error('Error cleaning up file:', cleanupError);
    }

    const processingTime = Date.now() - startTime;
    console.log(`Validation completed in ${processingTime}ms - Result: ${validationResult.isValid ? 'VALID' : 'INVALID'}`);

    res.json({
      ...validationResult,
      processingTime: `${processingTime}ms`,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('Validation error:', error);

    // Clean up file on error
    if (req.file) {
      try {
        await fs.unlink(req.file.path);
      } catch (cleanupError) {
        console.error('Error cleaning up file:', cleanupError);
      }
    }

    res.status(500).json({
      error: 'Image validation failed',
      message: error.message,
      timestamp: new Date().toISOString()
    });
  }
});

// Ticket classification endpoint with quality validation
app.post('/api/classify-ticket', upload.single('image'), async (req, res) => {
  const startTime = Date.now();
  
  try {
    if (!req.file) {
      return res.status(400).json({
        error: 'No image file provided',
        message: 'Please upload an image file'
      });
    }

    console.log(`Classifying ticket image: ${req.file.filename}`);

    // Run both classification and quality validation
    const classificationResult = await ticketClassifier.classifyImage(req.file.path);
    
    console.log(`Classification: ${classificationResult.predictedClass} (${classificationResult.confidence.toFixed(1)}%)`);

    // Always check quality regardless of classification result
    console.log('Running quality validation...');
    const qualityResult = await imageValidator.validateImage(req.file.path);
    
    // Combine both results
    const finalResult = {
      ...classificationResult,
      qualityScore: qualityResult.qualityScore,
      qualityMetrics: qualityResult.metrics,
      qualityReasons: qualityResult.reasons,
      imageInfo: qualityResult.imageInfo,
      // Final validation: must be ticket with high confidence AND good quality
      isValid: classificationResult.isValid && qualityResult.isValid,
      message: classificationResult.isValid && qualityResult.isValid 
        ? 'Image is valid - High quality ticket detected'
        : classificationResult.isValid && !qualityResult.isValid
        ? `Ticket detected but quality is poor: ${qualityResult.message}`
        : !classificationResult.isValid && qualityResult.isValid
        ? `Quality is good but ${classificationResult.message.toLowerCase()}`
        : `${classificationResult.message} and quality issues: ${qualityResult.message}`
    };

    // Clean up uploaded file
    try {
      await fs.unlink(req.file.path);
    } catch (cleanupError) {
      console.error('Error cleaning up file:', cleanupError);
    }

    const processingTime = Date.now() - startTime;
    console.log(`Classification completed in ${processingTime}ms - Result: ${finalResult.isValid ? 'VALID' : 'INVALID'}`);

    res.json({
      ...finalResult,
      processingTime: `${processingTime}ms`,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('Classification error:', error);

    // Clean up file on error
    if (req.file) {
      try {
        await fs.unlink(req.file.path);
      } catch (cleanupError) {
        console.error('Error cleaning up file:', cleanupError);
      }
    }

    res.status(500).json({
      error: 'Ticket classification failed',
      message: error.message,
      timestamp: new Date().toISOString()
    });
  }
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('Server error:', err);
  
  if (err instanceof multer.MulterError) {
    if (err.code === 'LIMIT_FILE_SIZE') {
      return res.status(400).json({
        error: 'File too large',
        message: 'Image size must be less than 10MB'
      });
    }
  }

  res.status(500).json({
    error: 'Internal server error',
    message: err.message
  });
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({
    error: 'Not found',
    message: 'The requested endpoint does not exist'
  });
});

// Start server
app.listen(PORT, '0.0.0.0', () => {
  console.log('='.repeat(50));
  console.log('Mobile Enhancement Server');
  console.log('='.repeat(50));
  console.log(`Server running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/health`);
  console.log(`API endpoint: http://localhost:${PORT}/api/validate-image`);
  console.log(`Network URL: http://192.168.1.152:${PORT}/api/validate-image`);
  console.log('='.repeat(50));
});

module.exports = app;
