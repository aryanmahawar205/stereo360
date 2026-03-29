import React, { useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Alert } from 'react-native';
import { CameraView, useCameraPermissions } from 'expo-camera';
import apiService from '../services/api';

export default function QRScanScreen({ navigation }) {
  const [permission, requestPermission] = useCameraPermissions();
  const [scanned, setScanned] = useState(false);

  if (!permission) {
    return (
      <View style={styles.container}>
        <Text style={styles.message}>Loading camera...</Text>
      </View>
    );
  }

  if (!permission.granted) {
    return (
      <View style={styles.container}>
        <Text style={styles.message}>Camera permission is needed</Text>
        <TouchableOpacity style={styles.permissionButton} onPress={requestPermission}>
          <Text style={styles.permissionButtonText}>Grant Permission</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const generateDeviceId = () => {
    return `device_${Math.random().toString(16).slice(2)}_${Date.now()}`;
  };

  const handleBarcodeScanned = async ({ data }) => {
    if (scanned) return;
    setScanned(true);

    try {
      const connectionInfo = JSON.parse(data);
      console.log('📱 QR Data:', data);
      console.log('✅ QR Scanned:', connectionInfo);

      if (!connectionInfo.http_url || !connectionInfo.mqtt_broker) {
        Alert.alert('Invalid QR Code', 'Missing connection information');
        setScanned(false);
        return;
      }

      // Set API base URL
      apiService.setBaseURL(connectionInfo.http_url);

      // Register device
      const deviceId = generateDeviceId();
      console.log('📡 Registering device...', deviceId);
      const deviceInfo = await apiService.registerDevice('My iPhone', deviceId);
      console.log('✅ Device registered:', deviceInfo);

      // Navigate to Player
      navigation.navigate('Player', {
        connectionInfo,
        deviceInfo,
      });
    } catch (error) {
      console.error('❌ Error:', error);
      Alert.alert('Connection Error', error.message);
      setScanned(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Scan QR Code</Text>
      <Text style={styles.subtitle}>Point camera at laptop screen</Text>

      <CameraView
        style={StyleSheet.absoluteFillObject}
        barcodeScannerSettings={{
          barcodeTypes: ['qr'],
        }}
        onBarcodeScanned={scanned ? undefined : handleBarcodeScanned}
      />

      {scanned && (
        <TouchableOpacity
          style={styles.scanAgainButton}
          onPress={() => setScanned(false)}
        >
          <Text style={styles.scanAgainText}>Tap to Scan Again</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#000',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    position: 'absolute',
    top: 100,
    zIndex: 10,
    color: 'white',
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 15,
    borderRadius: 10,
  },
  subtitle: {
    fontSize: 16,
    position: 'absolute',
    top: 150,
    zIndex: 10,
    color: 'white',
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 10,
    borderRadius: 5,
  },
  message: {
    fontSize: 18,
    color: 'white',
    marginBottom: 20,
  },
  permissionButton: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 30,
    paddingVertical: 15,
    borderRadius: 10,
  },
  permissionButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  scanAgainButton: {
    position: 'absolute',
    bottom: 100,
    backgroundColor: 'white',
    paddingHorizontal: 30,
    paddingVertical: 15,
    borderRadius: 10,
    zIndex: 10,
  },
  scanAgainText: {
    color: '#000',
    fontSize: 16,
    fontWeight: 'bold',
  },
});