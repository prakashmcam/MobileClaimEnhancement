const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

const API_URL = 'http://localhost:3000/api/validate-image';

/**
 * Test script for image validation API
 * This demonstrates how to test the API with sample images
 */

async function testHealthCheck() {
  console.log('\n📋 Testing Health Check...');
  try {
    const response = await axios.get('http://localhost:3000/health');
    console.log('✅ Health Check:', response.data);
  } catch (error) {
    console.error('❌ Health Check Failed:', error.message);
  }
}

async function testImageValidation(imagePath) {
  console.log(`\n🔍 Testing Image Validation: ${path.basename(imagePath)}`);
  
  try {
    // Check if file exists
    if (!fs.existsSync(imagePath)) {
      console.error(`❌ File not found: ${imagePath}`);
      console.log('💡 Create a test image or provide a valid path');
      return;
    }

    const form = new FormData();
    form.append('image', fs.createReadStream(imagePath));

    const response = await axios.post(API_URL, form, {
      headers: {
        ...form.getHeaders(),
      },
    });

    console.log('\n📊 Validation Results:');
    console.log('=' .repeat(60));
    console.log(`Status: ${response.data.isValid ? '✅ VALID' : '❌ INVALID'}`);
    console.log(`Quality Score: ${response.data.qualityScore.toFixed(1)}%`);
    console.log(`Processing Time: ${response.data.processingTime}`);
    
    console.log('\n📈 Metrics:');
    console.log(`  Sharpness: ${response.data.metrics.sharpness.toFixed(2)}`);
    console.log(`  Blur Score: ${response.data.metrics.blurScore.toFixed(2)}`);
    console.log(`  Brightness: ${response.data.metrics.brightness.toFixed(2)}`);
    console.log(`  Contrast: ${response.data.metrics.contrast.toFixed(2)}`);

    if (response.data.reasons && response.data.reasons.length > 0) {
      console.log('\n⚠️  Issues Detected:');
      response.data.reasons.forEach(reason => {
        console.log(`  • ${reason}`);
      });
    }

    console.log(`\n💬 Message: ${response.data.message}`);
    
    console.log('\n📷 Image Info:');
    console.log(`  Dimensions: ${response.data.imageInfo.width}x${response.data.imageInfo.height}`);
    console.log(`  Format: ${response.data.imageInfo.format}`);
    console.log(`  Size: ${response.data.imageInfo.size}`);
    console.log('=' .repeat(60));

  } catch (error) {
    console.error('\n❌ Validation Failed:');
    if (error.response) {
      console.error(`Status: ${error.response.status}`);
      console.error('Response:', error.response.data);
    } else {
      console.error(error.message);
    }
  }
}

async function runTests() {
  console.log('🚀 Mobile Enhancement Server - API Test Suite');
  console.log('=' .repeat(60));

  // Test health check
  await testHealthCheck();

  // Test with sample image (you'll need to provide your own test images)
  console.log('\n' + '='.repeat(60));
  console.log('📝 Image Validation Tests');
  console.log('='.repeat(60));
  
  // Example: Test with a sample image
  // Replace with actual image paths for testing
  const testImages = [
    './test-images/good-quality.jpg',
    './test-images/blurry.jpg',
    './test-images/dark.jpg',
  ];

  console.log('\n💡 To test, place images in ./test-images/ directory');
  console.log('   or modify the testImages array with your image paths\n');

  for (const imagePath of testImages) {
    if (fs.existsSync(imagePath)) {
      await testImageValidation(imagePath);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Wait 1s between tests
    }
  }

  console.log('\n✨ Tests Complete!\n');
}

// Check if server is running before running tests
async function checkServerRunning() {
  try {
    await axios.get('http://localhost:3000/health', { timeout: 2000 });
    return true;
  } catch (error) {
    return false;
  }
}

// Main execution
(async () => {
  const isRunning = await checkServerRunning();
  
  if (!isRunning) {
    console.error('❌ Server is not running!');
    console.log('💡 Start the server first:');
    console.log('   cd MobileEnhancementServer');
    console.log('   npm start\n');
    process.exit(1);
  }

  await runTests();
})();
