import * as FileSystem from 'expo-file-system';
import { Platform } from 'react-native';

class APIService {
  constructor() {
    this.baseURL = null;
    this.deviceInfo = null;
  }

  setBaseURL(ip, port) {
    this.baseURL = `http://${ip}:${port}`;
  }

  async registerDevice(deviceName) {
    try {
      const response = await fetch(`${this.baseURL}/api/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          device_name: deviceName,
          // IP will be auto-detected by server from request
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Registration failed');
      }

      const data = await response.json();
      this.deviceInfo = data;
      
      console.log('Registered:', data);
      return data; // { channel: "left", device_id: 1, message: "..." }
      
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  }

  async downloadAudio(channel) {
    try {
      const audioURL = `${this.baseURL}/audio/${channel}`;
      const fileUri = FileSystem.documentDirectory + `${channel}_channel.wav`;
      
      console.log(`Downloading ${channel} channel...`);
      
      const downloadResumable = FileSystem.createDownloadResumable(
        audioURL,
        fileUri,
        {},
        (downloadProgress) => {
          const progress = downloadProgress.totalBytesWritten / downloadProgress.totalBytesExpectedToWrite;
          console.log(`Download progress: ${(progress * 100).toFixed(0)}%`);
        }
      );

      const result = await downloadResumable.downloadAsync();
      console.log('Downloaded to:', result.uri);
      
      return result.uri;
      
    } catch (error) {
      console.error('Download error:', error);
      throw error;
    }
  }
}

export default new APIService();