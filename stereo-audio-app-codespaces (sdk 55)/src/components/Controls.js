import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Slider } from 'react-native';
import mqttService from '../services/mqtt';

export default function Controls({ sound, isPlaying, onPlayStateChange }) {
  const [position, setPosition] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState(1.0);

  useEffect(() => {
    // Update position periodically
    const interval = setInterval(async () => {
      if (sound) {
        const status = await sound.getStatusAsync();
        if (status.isLoaded) {
          setPosition(status.positionMillis);
          setDuration(status.durationMillis);
        }
      }
    }, 500);

    return () => clearInterval(interval);
  }, [sound]);

  const handlePlay = () => {
    // Publish MQTT command (so ALL phones play)
    mqttService.publish('control/play', {
      command: 'play',
      timestamp: Date.now() / 1000,
    });
  };

  const handlePause = () => {
    mqttService.publish('control/pause', {
      command: 'pause',
      timestamp: Date.now() / 1000,
    });
  };

  const handleSeekForward = () => {
    const newPosition = Math.min(position + 10000, duration);
    mqttService.publish('control/seek', {
      command: 'seek',
      position_ms: newPosition,
      timestamp: Date.now() / 1000,
    });
  };

  const handleSeekBackward = () => {
    const newPosition = Math.max(position - 10000, 0);
    mqttService.publish('control/seek', {
      command: 'seek',
      position_ms: newPosition,
      timestamp: Date.now() / 1000,
    });
  };

  const handleSpeedChange = (newSpeed) => {
    setSpeed(newSpeed);
    mqttService.publish('control/speed', {
      command: 'speed',
      speed: newSpeed,
      timestamp: Date.now() / 1000,
    });
  };

  const formatTime = (millis) => {
    const totalSeconds = Math.floor(millis / 1000);
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  return (
    <View style={styles.container}>
      {/* Progress Bar */}
      <View style={styles.progressContainer}>
        <Text style={styles.timeText}>{formatTime(position)}</Text>
        <View style={styles.progressBar}>
          <View
            style={[
              styles.progressFill,
              { width: `${(position / duration) * 100}%` },
            ]}
          />
        </View>
        <Text style={styles.timeText}>{formatTime(duration)}</Text>
      </View>

      {/* Main Controls */}
      <View style={styles.mainControls}>
        {/* Seek Backward */}
        <TouchableOpacity
          style={styles.controlButton}
          onPress={handleSeekBackward}
        >
          <Text style={styles.buttonText}>⏪ 10s</Text>
        </TouchableOpacity>

        {/* Play/Pause */}
        <TouchableOpacity
          style={[styles.controlButton, styles.playButton]}
          onPress={isPlaying ? handlePause : handlePlay}
        >
          <Text style={styles.playButtonText}>
            {isPlaying ? '⏸️' : '▶️'}
          </Text>
        </TouchableOpacity>

        {/* Seek Forward */}
        <TouchableOpacity
          style={styles.controlButton}
          onPress={handleSeekForward}
        >
          <Text style={styles.buttonText}>10s ⏩</Text>
        </TouchableOpacity>
      </View>

      {/* Speed Control */}
      <View style={styles.speedContainer}>
        <Text style={styles.speedLabel}>Playback Speed: {speed.toFixed(1)}x</Text>
        <View style={styles.speedButtons}>
          <TouchableOpacity
            style={styles.speedButton}
            onPress={() => handleSpeedChange(0.5)}
          >
            <Text style={styles.speedButtonText}>0.5x</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.speedButton}
            onPress={() => handleSpeedChange(1.0)}
          >
            <Text style={styles.speedButtonText}>1.0x</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.speedButton}
            onPress={() => handleSpeedChange(1.5)}
          >
            <Text style={styles.speedButtonText}>1.5x</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={styles.speedButton}
            onPress={() => handleSpeedChange(2.0)}
          >
            <Text style={styles.speedButtonText}>2.0x</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* Info */}
      <View style={styles.infoContainer}>
        <Text style={styles.infoText}>
          💡 Controls sync across all devices via MQTT
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
    padding: 20,
    backgroundColor: 'white',
    borderRadius: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 5,
  },
  progressContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 20,
  },
  timeText: {
    fontSize: 12,
    color: '#666',
    width: 40,
  },
  progressBar: {
    flex: 1,
    height: 4,
    backgroundColor: '#e0e0e0',
    borderRadius: 2,
    marginHorizontal: 10,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#007AFF',
  },
  mainControls: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
  },
  controlButton: {
    backgroundColor: '#f0f0f0',
    paddingHorizontal: 20,
    paddingVertical: 12,
    borderRadius: 25,
    marginHorizontal: 5,
  },
  playButton: {
    backgroundColor: '#007AFF',
    paddingHorizontal: 30,
    paddingVertical: 15,
  },
  buttonText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
  },
  playButtonText: {
    fontSize: 24,
    color: 'white',
  },
  speedContainer: {
    marginBottom: 15,
  },
  speedLabel: {
    fontSize: 14,
    fontWeight: '600',
    marginBottom: 10,
    textAlign: 'center',
    color: '#333',
  },
  speedButtons: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  speedButton: {
    backgroundColor: '#f0f0f0',
    paddingHorizontal: 15,
    paddingVertical: 8,
    borderRadius: 15,
  },
  speedButtonText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#666',
  },
  infoContainer: {
    backgroundColor: '#f8f8f8',
    padding: 10,
    borderRadius: 8,
    marginTop: 10,
  },
  infoText: {
    fontSize: 12,
    color: '#666',
    textAlign: 'center',
  },
});