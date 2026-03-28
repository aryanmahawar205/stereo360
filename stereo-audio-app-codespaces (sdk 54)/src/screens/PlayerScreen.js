import React, { useState, useEffect, useRef } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ActivityIndicator, ScrollView } from 'react-native';
import { Audio } from 'expo-av';
import apiService from '../services/api';
import mqttService from '../services/mqtt';
import Controls from '../components/Controls';

export default function PlayerScreen({ route, navigation }) {
  const { connectionInfo, deviceInfo } = route.params;
  const [sound, setSound] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [showControls, setShowControls] = useState(false);
  const audioUri = useRef(null);

  useEffect(() => {
    setupAudio();
    return () => {
      if (sound) {
        sound.unloadAsync();
      }
      mqttService.disconnect();
    };
  }, []);

  const setupAudio = async () => {
    try {
      console.log(`🎵 Setting up ${deviceInfo.channel} channel...`);
      
      audioUri.current = await apiService.downloadAudio(deviceInfo.channel);
      
      await Audio.setAudioModeAsync({
        allowsRecordingIOS: false,
        playsInSilentModeIOS: true,
        staysActiveInBackground: true,
        shouldDuckAndroid: true,
      });

      const { sound: audioSound } = await Audio.Sound.createAsync(
        { uri: audioUri.current },
        { shouldPlay: false }
      );
      
      setSound(audioSound);
      console.log('✅ Audio loaded');
      
      await mqttService.connect(
        connectionInfo.mqtt_broker, 
        connectionInfo.mqtt_port
      );
      
      mqttService.subscribe('control/play', handlePlayCommand);
      mqttService.subscribe('control/pause', handlePauseCommand);
      mqttService.subscribe('control/seek', handleSeekCommand);
      mqttService.subscribe('control/speed', handleSpeedCommand);
      
      setIsLoading(false);
      console.log('✅ Setup complete!');
      
    } catch (error) {
      console.error('❌ Setup error:', error);
      alert('Error setting up audio: ' + error.message);
    }
  };

  const handlePlayCommand = async (data) => {
    console.log('▶️ Play command received');
    if (sound) {
      await sound.playAsync();
      setIsPlaying(true);
    }
  };

  const handlePauseCommand = async (data) => {
    console.log('⏸️ Pause command received');
    if (sound) {
      await sound.pauseAsync();
      setIsPlaying(false);
    }
  };

  const handleSeekCommand = async (data) => {
    console.log('⏩ Seek command:', data.position_ms);
    if (sound) {
      await sound.setPositionAsync(data.position_ms);
    }
  };

  const handleSpeedCommand = async (data) => {
    console.log('⚡ Speed command:', data.speed);
    if (sound) {
      await sound.setRateAsync(data.speed, true);
    }
  };

  if (isLoading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
        <Text style={styles.loadingText}>Setting up audio...</Text>
        <Text style={styles.channelText}>Channel: {deviceInfo.channel.toUpperCase()}</Text>
      </View>
    );
  }

  return (
    <ScrollView style={styles.scrollContainer}>
      <View style={styles.container}>
        <Text style={styles.title}>🎵 Stereo Audio Player</Text>
        
        <View style={[
          styles.channelBadge,
          { backgroundColor: deviceInfo.channel === 'left' ? '#FF6B6B' : '#4ECDC4' }
        ]}>
          <Text style={styles.channelLabel}>
            {deviceInfo.channel.toUpperCase()} SPEAKER
          </Text>
        </View>

        <View style={styles.statusContainer}>
          <Text style={styles.statusText}>
            {isPlaying ? '▶️ Playing' : '⏸️ Ready'}
          </Text>
          <Text style={styles.infoText}>
            Connected to MQTT broker
          </Text>
        </View>

        <TouchableOpacity
          style={styles.toggleButton}
          onPress={() => setShowControls(!showControls)}
        >
          <Text style={styles.toggleButtonText}>
            {showControls ? '🔼 Hide Controls' : '🔽 Show Controls'}
          </Text>
        </TouchableOpacity>

        {showControls && (
          <View style={styles.controlsWrapper}>
            <Controls
              sound={sound}
              isPlaying={isPlaying}
              onPlayStateChange={setIsPlaying}
            />
          </View>
        )}

        <View style={styles.helpContainer}>
          <Text style={styles.helpTitle}>📖 How to use:</Text>
          <Text style={styles.helpText}>
            • Both phones must be connected{'\n'}
            • Use laptop controls to play/pause{'\n'}
            • Or use phone controls (syncs automatically){'\n'}
            • Audio syncs via MQTT across all devices
          </Text>
        </View>

        <View style={styles.connectionInfo}>
          <Text style={styles.connectionTitle}>🔗 Connection Info:</Text>
          <Text style={styles.connectionText}>
            Device ID: {deviceInfo.device_id}
          </Text>
          <Text style={styles.connectionText}>
            Channel: {deviceInfo.channel}
          </Text>
          <Text style={styles.connectionText}>
            MQTT: {connectionInfo.mqtt_broker}
          </Text>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  scrollContainer: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f5f5f5',
  },
  container: {
    flex: 1,
    alignItems: 'center',
    padding: 20,
    paddingTop: 60,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 30,
    color: '#333',
  },
  channelBadge: {
    paddingHorizontal: 40,
    paddingVertical: 20,
    borderRadius: 30,
    marginBottom: 30,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 3.84,
    elevation: 5,
  },
  channelLabel: {
    color: 'white',
    fontSize: 24,
    fontWeight: 'bold',
  },
  statusContainer: {
    alignItems: 'center',
    marginBottom: 20,
  },
  statusText: {
    fontSize: 20,
    marginBottom: 5,
    fontWeight: '600',
  },
  infoText: {
    fontSize: 14,
    color: '#666',
  },
  toggleButton: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 30,
    paddingVertical: 12,
    borderRadius: 25,
    marginBottom: 20,
  },
  toggleButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: '600',
  },
  controlsWrapper: {
    width: '100%',
    marginBottom: 20,
  },
  helpContainer: {
    backgroundColor: 'white',
    padding: 20,
    borderRadius: 15,
    marginBottom: 20,
    width: '100%',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  helpTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#333',
  },
  helpText: {
    fontSize: 14,
    color: '#666',
    lineHeight: 22,
  },
  connectionInfo: {
    backgroundColor: '#f8f8f8',
    padding: 15,
    borderRadius: 10,
    width: '100%',
  },
  connectionTitle: {
    fontSize: 14,
    fontWeight: 'bold',
    marginBottom: 8,
    color: '#333',
  },
  connectionText: {
    fontSize: 12,
    color: '#666',
    marginBottom: 4,
  },
  loadingText: {
    marginTop: 20,
    fontSize: 18,
    color: '#333',
  },
  channelText: {
    marginTop: 10,
    fontSize: 14,
    color: '#666',
  },
});