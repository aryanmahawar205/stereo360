import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, Button, Alert } from 'react-native';
// import { BarCodeScanner } from 'expo-barcode-scanner';
import { CameraView, useCameraPermissions } from 'expo-camera';

export default function QRScanScreen({ onScanSuccess }) {
  const [hasPermission, setHasPermission] = useState(null);
  const [scanned, setScanned] = useState(false);

  useEffect(() => {
    (async () => {
      const { status } = await BarCodeScanner.requestPermissionsAsync();
      setHasPermission(status === 'granted');
    })();
  }, []);

  const handleBarCodeScanned = ({ type, data }) => {
    setScanned(true);
    
    try {
      const connectionInfo = JSON.parse(data);
      console.log('QR Scanned:', connectionInfo);
      
      if (!connectionInfo.http_url || !connectionInfo.mqtt_broker) {
        Alert.alert('Invalid QR Code', 'Missing connection information');
        setScanned(false);
        return;
      }
      
      onScanSuccess(connectionInfo);
      
    } catch (error) {
      console.error('QR Parse Error:', error);
      Alert.alert('Invalid QR Code', 'Could not parse connection info');
      setScanned(false);
    }
  };

  if (hasPermission === null) {
    return (
      <View style={styles.container}>
        <Text style={styles.message}>Requesting camera permission...</Text>
      </View>
    );
  }
  
  if (hasPermission === false) {
    return (
      <View style={styles.container}>
        <Text style={styles.message}>No access to camera</Text>
        <Text style={styles.submessage}>Please enable camera in Settings</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Scan QR Code</Text>
      <Text style={styles.subtitle}>Point camera at laptop screen</Text>
      
      <BarCodeScanner
        onBarCodeScanned={scanned ? undefined : handleBarCodeScanned}
        style={StyleSheet.absoluteFillObject}
      />
      
      {scanned && (
        <View style={styles.buttonContainer}>
          <Button 
            title="Tap to Scan Again" 
            onPress={() => setScanned(false)}
            color="#007AFF"
          />
        </View>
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
    marginBottom: 10,
    position: 'absolute',
    top: 100,
    zIndex: 1,
    color: 'white',
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 15,
    borderRadius: 10,
  },
  subtitle: {
    fontSize: 16,
    position: 'absolute',
    top: 150,
    zIndex: 1,
    color: 'white',
    backgroundColor: 'rgba(0,0,0,0.7)',
    padding: 10,
    borderRadius: 5,
  },
  message: {
    fontSize: 18,
    color: 'white',
    marginBottom: 10,
  },
  submessage: {
    fontSize: 14,
    color: '#ccc',
  },
  buttonContainer: {
    position: 'absolute',
    bottom: 100,
    backgroundColor: 'white',
    padding: 10,
    borderRadius: 10,
  },
});