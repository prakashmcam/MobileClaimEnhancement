import React, { useState } from 'react';
import {
  StyleSheet,
  View,
  Image,
  ScrollView,
  Alert,
  Platform,
} from 'react-native';
import {
  Provider as PaperProvider,
  Button,
  Card,
  Title,
  Paragraph,
  ActivityIndicator,
  Chip,
  Divider,
} from 'react-native-paper';
import * as ImagePicker from 'expo-image-picker';
import { StatusBar } from 'expo-status-bar';
import axios from 'axios';

// Update this to your backend server URL
// iOS Simulator can use localhost, Android emulator needs network IP
const API_URL = Platform.OS === 'android' 
  ? 'http://192.168.1.152:3000/api/classify-ticket'
  : 'http://localhost:3000/api/classify-ticket';

const QUALITY_API_URL = Platform.OS === 'android' 
  ? 'http://192.168.1.152:3000/api/validate-image'
  : 'http://localhost:3000/api/validate-image';

export default function App() {
  const [imageUri, setImageUri] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const requestPermissions = async () => {
    const cameraPermission = await ImagePicker.requestCameraPermissionsAsync();
    const galleryPermission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    
    if (cameraPermission.status !== 'granted' || galleryPermission.status !== 'granted') {
      Alert.alert('Permission Required', 'Camera and gallery permissions are required to use this app.');
      return false;
    }
    return true;
  };

  const takePicture = async () => {
    const hasPermission = await requestPermissions();
    if (!hasPermission) return;

    try {
      const result = await ImagePicker.launchCameraAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: false,
        quality: 1,
      });

      if (!result.canceled) {
        setImageUri(result.assets[0].uri);
        setResult(null);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to take picture: ' + error.message);
    }
  };

  const pickImage = async () => {
    const hasPermission = await requestPermissions();
    if (!hasPermission) return;

    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: false,
        quality: 1,
      });

      if (!result.canceled) {
        setImageUri(result.assets[0].uri);
        setResult(null);
      }
    } catch (error) {
      Alert.alert('Error', 'Failed to pick image: ' + error.message);
    }
  };

  const validateImage = async () => {
    if (!imageUri) {
      Alert.alert('No Image', 'Please take a picture or select an image first.');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('image', {
        uri: imageUri,
        type: 'image/jpeg',
        name: 'claim-image.jpg',
      });

      console.log('Sending request to:', API_URL);
      const response = await axios.post(API_URL, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // Increased to 60 seconds
      });

      console.log('Response received:', response.data);
      setResult(response.data);
    } catch (error) {
      console.error('Validation error:', error);
      let errorMessage = 'Failed to validate image';
      
      if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timeout - server took too long to respond. Please check if the server is running.';
      } else if (error.code === 'ERR_NETWORK' || error.message.includes('Network Error')) {
        errorMessage = 'Cannot connect to server. Please ensure the server is running at ' + API_URL;
      } else if (error.response) {
        errorMessage = error.response.data?.error || error.message;
      } else {
        errorMessage = error.message;
      }
      
      Alert.alert('Validation Failed', errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const resetApp = () => {
    setImageUri(null);
    setResult(null);
  };

  const getQualityColor = (score) => {
    if (score >= 80) return '#4caf50';
    if (score >= 60) return '#ff9800';
    return '#f44336';
  };

  return (
    <PaperProvider>
      <View style={styles.container}>
        <StatusBar style="auto" />
        
        <ScrollView style={styles.scrollView} contentContainerStyle={styles.scrollContent}>
          <Card style={styles.headerCard}>
            <Card.Content>
              <Title style={styles.title}>Ticket Image Validator</Title>
              <Paragraph style={styles.subtitle}>
                Capture or select a ticket image to validate
              </Paragraph>
            </Card.Content>
          </Card>

          <View style={styles.buttonContainer}>
            <Button
              mode="contained"
              icon="camera"
              onPress={takePicture}
              style={styles.button}
              disabled={loading}
            >
              Take Picture
            </Button>
            
            <Button
              mode="contained"
              icon="image"
              onPress={pickImage}
              style={styles.button}
              disabled={loading}
            >
              Pick from Gallery
            </Button>
          </View>

          {imageUri && (
            <Card style={styles.imageCard}>
              <Card.Content>
                <Title>Selected Image</Title>
                <Image source={{ uri: imageUri }} style={styles.image} />
                
                <View style={styles.actionButtons}>
                  <Button
                    mode="contained"
                    onPress={validateImage}
                    loading={loading}
                    disabled={loading}
                    style={styles.validateButton}
                  >
                    {loading ? 'Validating...' : 'Validate Image'}
                  </Button>
                  
                  <Button
                    mode="outlined"
                    onPress={resetApp}
                    disabled={loading}
                    style={styles.resetButton}
                  >
                    Clear
                  </Button>
                </View>
              </Card.Content>
            </Card>
          )}

          {loading && (
            <Card style={styles.resultCard}>
              <Card.Content>
                <ActivityIndicator size="large" />
                <Paragraph style={styles.loadingText}>
                  Analyzing image quality...
                </Paragraph>
              </Card.Content>
            </Card>
          )}

          {result && !loading && (
            <Card style={styles.resultCard}>
              <Card.Content>
                <Title>Validation Results</Title>
                <Divider style={styles.divider} />
                
                {/* Ticket Classification Status */}
                <View style={styles.resultRow}>
                  <Paragraph style={styles.label}>Ticket Status:</Paragraph>
                  <Chip
                    mode="flat"
                    style={[
                      styles.chip,
                      { backgroundColor: result.isValid ? '#4caf50' : '#f44336' }
                    ]}
                    textStyle={{ color: 'white', fontWeight: 'bold' }}
                  >
                    {result.isValid ? 'VALID TICKET' : result.isTicket ? 'TICKET (LOW CONFIDENCE)' : 'NO TICKET'}
                  </Chip>
                </View>

                {/* Confidence Score */}
                {result.confidence && (
                  <View style={styles.resultRow}>
                    <Paragraph style={styles.label}>Confidence:</Paragraph>
                    <Chip
                      mode="flat"
                      style={[
                        styles.chip,
                        { backgroundColor: result.confidence > 50 ? '#4caf50' : '#ff9800' }
                      ]}
                      textStyle={{ color: 'white', fontWeight: 'bold' }}
                    >
                      {result.confidence.toFixed(1)}% {result.confidence > 50 ? '(Higher Confidence)' : '(Lower Confidence)'}
                    </Chip>
                  </View>
                )}

                {/* Classification Details */}
                {result.scores && (
                  <>
                    <Divider style={styles.divider} />
                    <Title style={styles.metricsTitle}>Classification Scores</Title>
                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Ticket:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.scores.ticket.toFixed(1)}%
                      </Paragraph>
                    </View>
                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Not Ticket:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.scores['not-ticket'].toFixed(1)}%
                      </Paragraph>
                    </View>
                  </>
                )}

                {/* Quality Metrics (if available) */}
                {result.qualityScore && (
                  <>
                    <Divider style={styles.divider} />
                    <View style={styles.resultRow}>
                      <Paragraph style={styles.label}>Quality Score:</Paragraph>
                      <Chip
                        mode="flat"
                        style={[
                          styles.chip,
                          { backgroundColor: getQualityColor(result.qualityScore) }
                        ]}
                        textStyle={{ color: 'white', fontWeight: 'bold' }}
                      >
                        {result.qualityScore.toFixed(1)}%
                      </Chip>
                    </View>

                    <Title style={styles.metricsTitle}>Quality Metrics</Title>
                    
                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Sharpness:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.qualityMetrics.sharpness.toFixed(2)}
                      </Paragraph>
                    </View>

                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Blur Score:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.qualityMetrics.blurScore.toFixed(2)}
                      </Paragraph>
                    </View>

                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Brightness:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.qualityMetrics.brightness.toFixed(2)}
                      </Paragraph>
                    </View>

                    <View style={styles.metricRow}>
                      <Paragraph style={styles.metricLabel}>Contrast:</Paragraph>
                      <Paragraph style={styles.metricValue}>
                        {result.qualityMetrics.contrast.toFixed(2)}
                      </Paragraph>
                    </View>
                  </>
                )}

                {/* Quality Issues */}
                {result.qualityReasons && result.qualityReasons.length > 0 && (
                  <>
                    <Divider style={styles.divider} />
                    <Title style={styles.reasonsTitle}>Quality Issues</Title>
                    {result.qualityReasons.map((reason, index) => (
                      <Paragraph key={index} style={styles.reason}>
                        • {reason}
                      </Paragraph>
                    ))}
                  </>
                )}

                <Paragraph style={styles.message}>{result.message}</Paragraph>
              </Card.Content>
            </Card>
          )}
        </ScrollView>
      </View>
    </PaperProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
    paddingTop: 50,
  },
  headerCard: {
    marginBottom: 16,
    elevation: 4,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    color: '#1976d2',
  },
  subtitle: {
    textAlign: 'center',
    marginTop: 8,
    color: '#666',
  },
  buttonContainer: {
    marginBottom: 16,
  },
  button: {
    marginVertical: 8,
  },
  imageCard: {
    marginBottom: 16,
    elevation: 4,
  },
  image: {
    width: '100%',
    height: 300,
    borderRadius: 8,
    marginVertical: 16,
    resizeMode: 'contain',
  },
  actionButtons: {
    marginTop: 16,
  },
  validateButton: {
    marginBottom: 8,
  },
  resetButton: {
    marginTop: 8,
  },
  resultCard: {
    marginBottom: 16,
    elevation: 4,
  },
  loadingText: {
    textAlign: 'center',
    marginTop: 16,
    fontSize: 16,
  },
  divider: {
    marginVertical: 12,
  },
  resultRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginVertical: 8,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
  },
  chip: {
    paddingHorizontal: 8,
  },
  metricsTitle: {
    fontSize: 18,
    marginTop: 8,
    marginBottom: 12,
  },
  metricRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  metricLabel: {
    fontSize: 15,
    color: '#555',
  },
  metricValue: {
    fontSize: 15,
    fontWeight: '600',
    color: '#333',
  },
  reasonsTitle: {
    fontSize: 18,
    marginTop: 8,
    marginBottom: 8,
    color: '#f44336',
  },
  reason: {
    fontSize: 14,
    color: '#d32f2f',
    marginVertical: 4,
    paddingLeft: 8,
  },
  message: {
    marginTop: 16,
    fontSize: 14,
    fontStyle: 'italic',
    color: '#666',
    textAlign: 'center',
  },
});
