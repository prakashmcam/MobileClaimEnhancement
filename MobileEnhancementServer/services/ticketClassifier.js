const { spawn } = require('child_process');
const path = require('path');

/**
 * Ticket Image Classifier using TensorFlow Lite Model via Python
 * Classifies images as ticket or not-ticket with confidence scores
 */
class TicketClassifier {
  constructor() {
    this.pythonScript = path.join(__dirname, '../../test_model.py');
    this.venvPython = path.join(__dirname, '../../venv/bin/python');
  }

  /**
   * Classify image as ticket or not-ticket using Python script
   * @param {string} imagePath - Path to the image file
   * @returns {Promise<Object>} Classification result with confidence
   */
  async classifyImage(imagePath) {
    return new Promise((resolve, reject) => {
      try {
        // Spawn Python process to run classification
        const python = spawn(this.venvPython, [this.pythonScript, imagePath]);
        
        let outputData = '';
        let errorData = '';

        python.stdout.on('data', (data) => {
          outputData += data.toString();
        });

        python.stderr.on('data', (data) => {
          errorData += data.toString();
        });

        python.on('close', (code) => {
          if (code !== 0) {
            console.error('Python script error:', errorData);
            reject(new Error(`Failed to classify image: ${errorData}`));
            return;
          }

          try {
            // Parse the output to extract prediction
            const lines = outputData.split('\n');
            let prediction = null;
            let confidence = 0;
            let scores = { 'not-ticket': 0, 'ticket': 0 };

            // Look for prediction line
            for (const line of lines) {
              if (line.includes('Prediction:')) {
                prediction = line.split('Prediction:')[1].trim();
              } else if (line.includes('Confidence:')) {
                const confStr = line.split('Confidence:')[1].trim().replace('%', '');
                confidence = parseFloat(confStr);
              } else if (line.includes('All scores:')) {
                // Parse scores array
                const scoresMatch = line.match(/\[([\d\.\s]+)\]/);
                if (scoresMatch) {
                  const scoresArr = scoresMatch[1].trim().split(/\s+/).map(parseFloat);
                  if (scoresArr.length === 2) {
                    scores['not-ticket'] = scoresArr[0] * 100;
                    scores['ticket'] = scoresArr[1] * 100;
                  }
                }
              }
            }

            if (!prediction) {
              reject(new Error('Could not parse prediction from Python output'));
              return;
            }

            const isTicket = prediction.toLowerCase() === 'ticket';
            const isValid = isTicket;

            let message;
            if (isTicket) {
              message = `Image is valid - Detected as a ticket (${confidence.toFixed(1)}% confidence)`;
            } else {
              message = `No ticket - Image classified as not-ticket (${confidence.toFixed(1)}% confidence)`;
            }

            resolve({
              isValid: isValid,
              isTicket: isTicket,
              predictedClass: prediction.toLowerCase(),
              confidence: confidence,
              scores: scores,
              message: message
            });

          } catch (parseError) {
            console.error('Error parsing Python output:', parseError);
            console.error('Output was:', outputData);
            reject(new Error(`Failed to parse classification result: ${parseError.message}`));
          }
        });

        python.on('error', (error) => {
          console.error('Failed to start Python process:', error);
          reject(new Error(`Failed to start classification: ${error.message}`));
        });

      } catch (error) {
        console.error('Classification error:', error);
        reject(new Error(`Failed to classify image: ${error.message}`));
      }
    });
  }

  /**
   * Combined validation: ticket classification + quality check
   * @param {string} imagePath - Path to the image file
   * @param {Object} qualityMetrics - Image quality metrics from imageValidator
   * @returns {Promise<Object>} Combined validation result
   */
  async validateTicketImage(imagePath, qualityMetrics = null) {
    const classificationResult = await this.classifyImage(imagePath);
    
    // If quality metrics are provided, combine them
    if (qualityMetrics) {
      return {
        ...classificationResult,
        qualityScore: qualityMetrics.qualityScore,
        qualityMetrics: qualityMetrics.metrics,
        qualityReasons: qualityMetrics.reasons,
        // Final validation: must be ticket AND have good quality
        isValid: classificationResult.isValid && qualityMetrics.isValid
      };
    }

    return classificationResult;
  }
}

// Export singleton instance
module.exports = new TicketClassifier();
