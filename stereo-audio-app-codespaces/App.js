import React, { useState } from 'react';
import { SafeAreaView, StyleSheet } from 'react-native';
import QRScanScreen from './src/screens/QRScanScreen';
import PlayerScreen from './src/screens/PlayerScreen';
import apiService from './src/services/api';

export default function App() {
  const [connectionInfo, setConnectionInfo] = useState(null);
  const [deviceInfo, setDeviceInfo] = useState(null);
  const [currentScreen, setCurrentScreen] = useState('scan');

  const handleQRScanned = async (connInfo) => {
    try {
      console.log('Connection Info:', connInfo);
      
      // Set API base URL (works with both local and Codespaces)
      apiService.setBaseURL(connInfo.http_url);
      
      // Register device
      const devInfo = await apiService.registerDevice('My Phone');
      
      // Save connection info
      setConnectionInfo(connInfo);
      setDeviceInfo(devInfo);
      
      // Navigate to player
      setCurrentScreen('player');
      
    } catch (error) {
      alert('Connection failed: ' + error.message);
      console.error('Connection error:', error);
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      {currentScreen === 'scan' && (
        <QRScanScreen onScanSuccess={handleQRScanned} />
      )}
      
      {currentScreen === 'player' && (
        <PlayerScreen
          connectionInfo={connectionInfo}
          deviceInfo={deviceInfo}
        />
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
});