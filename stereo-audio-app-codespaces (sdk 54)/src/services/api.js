import * as FileSystem from 'expo-file-system';

class APIService {
  constructor() {
    this.baseURL = null;
    this.deviceInfo = null;
  }

  setBaseURL(url) {
    this.baseURL = url.replace(/\/$/, '');
    console.log('API Base URL:', this.baseURL);
  }

  async registerDevice(deviceName) {
    try {
      console.log(`Registering device: ${deviceName}`);
      
      const response = await fetch(`${this.baseURL}/api/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          device_name: deviceName,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Registration failed');
      }

      const data = await response.json();
      this.deviceInfo = data;
      
      console.log('✅ Registered:', data);
      return data;
      
    } catch (error) {
      console.error('❌ Registration error:', error);
      throw error;
    }
  }

  async downloadAudio(channel) {
    try {
      const audioURL = `${this.baseURL}/audio/${channel}`;
      const fileUri = FileSystem.documentDirectory + `${channel}_channel.wav`;
      
      console.log(`📥 Downloading ${channel} channel from ${audioURL}...`);
      
      const downloadResumable = FileSystem.createDownloadResumable(
        audioURL,
        fileUri,
        {},
        (downloadProgress) => {
          const progress = downloadProgress.totalBytesWritten / downloadProgress.totalBytesExpectedToWrite;
          console.log(`📊 Download progress: ${(progress * 100).toFixed(0)}%`);
        }
      );

      const result = await downloadResumable.downloadAsync();
      console.log('✅ Downloaded to:', result.uri);
      
      return result.uri;
      
    } catch (error) {
      console.error('❌ Download error:', error);
      throw error;
    }
  }
}

export default new APIService();