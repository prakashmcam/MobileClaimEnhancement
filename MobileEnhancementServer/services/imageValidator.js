const tf = require('@tensorflow/tfjs-node');
const sharp = require('sharp');
const fs = require('fs').promises;

/**
 * Image Quality Validator using TensorFlow
 * Validates images for blur, focus, brightness, and overall quality
 */
class ImageValidator {
  constructor() {
    this.thresholds = {
      minSharpness: 100,        // Laplacian variance threshold
      minBlurScore: 50,         // Minimum acceptable blur score
      minBrightness: 30,        // Too dark
      maxBrightness: 225,       // Too bright
      minContrast: 20,          // Minimum contrast
      minQualityScore: 60       // Overall quality threshold (0-100)
    };
  }

  /**
   * Main validation function
   * @param {string} imagePath - Path to the image file
   * @returns {Promise<Object>} Validation result with scores and metrics
   */
  async validateImage(imagePath) {
    try {
      // Load and preprocess image
      const imageBuffer = await fs.readFile(imagePath);
      const imageMetadata = await sharp(imageBuffer).metadata();

      // Resize for consistent processing (max 800px)
      const maxDimension = 800;
      let processedImage = sharp(imageBuffer);
      
      if (imageMetadata.width > maxDimension || imageMetadata.height > maxDimension) {
        processedImage = processedImage.resize(maxDimension, maxDimension, {
          fit: 'inside',
          withoutEnlargement: true
        });
      }

      // Convert to grayscale for analysis
      const grayBuffer = await processedImage
        .grayscale()
        .raw()
        .toBuffer({ resolveWithObject: true });

      // Get color version for brightness analysis
      const rgbBuffer = await sharp(imageBuffer)
        .resize(maxDimension, maxDimension, { fit: 'inside', withoutEnlargement: true })
        .raw()
        .toBuffer({ resolveWithObject: true });

      // Calculate quality metrics
      const sharpness = await this.calculateSharpness(grayBuffer);
      const blurScore = await this.calculateBlurScore(grayBuffer);
      const brightness = await this.calculateBrightness(rgbBuffer);
      const contrast = await this.calculateContrast(grayBuffer);

      // Determine overall quality score
      const qualityScore = this.calculateOverallQuality({
        sharpness,
        blurScore,
        brightness,
        contrast
      });

      // Validate against thresholds
      const validationResult = this.validateMetrics({
        sharpness,
        blurScore,
        brightness,
        contrast,
        qualityScore
      });

      return {
        isValid: validationResult.isValid,
        qualityScore: qualityScore,
        metrics: {
          sharpness: sharpness,
          blurScore: blurScore,
          brightness: brightness,
          contrast: contrast
        },
        reasons: validationResult.reasons,
        message: validationResult.message,
        imageInfo: {
          width: imageMetadata.width,
          height: imageMetadata.height,
          format: imageMetadata.format,
          size: `${(imageBuffer.length / 1024).toFixed(2)} KB`
        }
      };

    } catch (error) {
      console.error('Image validation error:', error);
      throw new Error(`Failed to validate image: ${error.message}`);
    }
  }

  /**
   * Calculate image sharpness using Laplacian variance
   * Higher values indicate sharper images
   * Using simple array operations instead of TensorFlow to avoid compatibility issues
   */
  async calculateSharpness(imageData) {
    const { data, info } = imageData;
    const { width, height } = info;

    // Laplacian operator for edge detection
    // Apply to a sample of the image to avoid processing entire large images
    const sampleSize = Math.min(400, width, height);
    let sum = 0;
    let count = 0;

    for (let y = 1; y < Math.min(height - 1, sampleSize); y++) {
      for (let x = 1; x < Math.min(width - 1, sampleSize); x++) {
        const idx = y * width + x;
        const center = data[idx];
        const top = data[(y - 1) * width + x];
        const bottom = data[(y + 1) * width + x];
        const left = data[y * width + (x - 1)];
        const right = data[y * width + (x + 1)];
        
        // Laplacian: -4*center + top + bottom + left + right
        const laplacian = Math.abs(-4 * center + top + bottom + left + right);
        sum += laplacian * laplacian;
        count++;
      }
    }

    // Return variance (measure of sharpness)
    return count > 0 ? sum / count : 0;
  }

  /**
   * Calculate blur score using gradient magnitude
   * Higher values indicate less blur
   * Using simple Sobel operator without TensorFlow
   */
  async calculateBlurScore(imageData) {
    const { data, info } = imageData;
    const { width, height } = info;

    const sampleSize = Math.min(400, width, height);
    let gradientSum = 0;
    let count = 0;

    // Apply Sobel operator
    for (let y = 1; y < Math.min(height - 1, sampleSize); y++) {
      for (let x = 1; x < Math.min(width - 1, sampleSize); x++) {
        // Get neighboring pixels
        const idx = y * width + x;
        const p1 = data[(y - 1) * width + (x - 1)];
        const p2 = data[(y - 1) * width + x];
        const p3 = data[(y - 1) * width + (x + 1)];
        const p4 = data[y * width + (x - 1)];
        const p6 = data[y * width + (x + 1)];
        const p7 = data[(y + 1) * width + (x - 1)];
        const p8 = data[(y + 1) * width + x];
        const p9 = data[(y + 1) * width + (x + 1)];

        // Sobel X and Y
        const gx = -p1 - 2 * p4 - p7 + p3 + 2 * p6 + p9;
        const gy = -p1 - 2 * p2 - p3 + p7 + 2 * p8 + p9;

        // Gradient magnitude
        const magnitude = Math.sqrt(gx * gx + gy * gy);
        gradientSum += magnitude;
        count++;
      }
    }

    return count > 0 ? gradientSum / count : 0;
  }

  /**
   * Calculate average brightness
   */
  async calculateBrightness(imageData) {
    const { data, info } = imageData;
    const { width, height, channels } = info;

    let sum = 0;
    const totalPixels = width * height;
    
    for (let i = 0; i < data.length; i += channels) {
      // Average RGB values for brightness
      if (channels === 3) {
        sum += (data[i] + data[i + 1] + data[i + 2]) / 3;
      } else {
        sum += data[i];
      }
    }

    return totalPixels > 0 ? sum / totalPixels : 0;
  }

  /**
   * Calculate image contrast using standard deviation
   */
  async calculateContrast(imageData) {
    const { data, info } = imageData;
    const { width, height } = info;

    const totalPixels = width * height;
    
    // Calculate mean
    let sum = 0;
    for (let i = 0; i < data.length; i++) {
      sum += data[i];
    }
    const mean = sum / data.length;

    // Calculate standard deviation
    let varianceSum = 0;
    for (let i = 0; i < data.length; i++) {
      const diff = data[i] - mean;
      varianceSum += diff * diff;
    }
    const variance = varianceSum / data.length;
    const stdDev = Math.sqrt(variance);

    return stdDev;
  }

  /**
   * Calculate overall quality score (0-100)
   */
  calculateOverallQuality(metrics) {
    const { sharpness, blurScore, brightness, contrast } = metrics;

    // Normalize metrics to 0-100 scale
    const sharpnessScore = Math.min((sharpness / this.thresholds.minSharpness) * 30, 30);
    const blurScoreNorm = Math.min((blurScore / this.thresholds.minBlurScore) * 30, 30);
    
    // Brightness score (penalize too dark or too bright)
    let brightnessScore = 20;
    if (brightness < this.thresholds.minBrightness || brightness > this.thresholds.maxBrightness) {
      brightnessScore = 10;
    }

    // Contrast score
    const contrastScore = Math.min((contrast / this.thresholds.minContrast) * 20, 20);

    const totalScore = sharpnessScore + blurScoreNorm + brightnessScore + contrastScore;
    
    return Math.min(Math.max(totalScore, 0), 100);
  }

  /**
   * Validate metrics against thresholds
   */
  validateMetrics(metrics) {
    const { sharpness, blurScore, brightness, contrast, qualityScore } = metrics;
    const reasons = [];

    if (sharpness < this.thresholds.minSharpness) {
      reasons.push('Image is not sharp enough - may be out of focus');
    }

    if (blurScore < this.thresholds.minBlurScore) {
      reasons.push('Image appears blurred - please retake with steady hand');
    }

    if (brightness < this.thresholds.minBrightness) {
      reasons.push('Image is too dark - increase lighting');
    }

    if (brightness > this.thresholds.maxBrightness) {
      reasons.push('Image is too bright - reduce lighting or avoid glare');
    }

    if (contrast < this.thresholds.minContrast) {
      reasons.push('Image has low contrast - details may not be visible');
    }

    const isValid = qualityScore >= this.thresholds.minQualityScore && reasons.length === 0;

    let message;
    if (isValid) {
      message = 'Image quality is acceptable for claim processing';
    } else if (qualityScore < 40) {
      message = 'Image quality is poor - please retake the image';
    } else if (qualityScore < 60) {
      message = 'Image quality is marginal - consider retaking for better results';
    } else {
      message = 'Image quality is acceptable but has minor issues';
    }

    return {
      isValid,
      reasons,
      message
    };
  }
}

// Export singleton instance
module.exports = new ImageValidator();
