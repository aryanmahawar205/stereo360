import * as FileSystem from 'expo-file-system';

class APIService {
  constructor() {
    this.baseURL = null;
    this.deviceInfo = null;
  }

  setBaseURL(url) {
    this.baseURL = url.replace(/\/$/, '');
    console.log('🌐 API Base URL:', this.baseURL);
  }

  async registerDevice(deviceName, deviceId) {
    try {
      console.log(`📡 Registering device: ${deviceName} (${deviceId})`);

      const response = await fetch(`${this.baseURL}/api/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          device_name: deviceName,
          device_id: deviceId,
        }),
      });

      // ✅ Read raw response first (prevents crash)
      const text = await response.text();

      console.log('🌐 STATUS:', response.status);
      console.log('🌐 RAW RESPONSE:', text);

      let data = null;

      // ✅ Safe JSON parsing
      try {
        data = text ? JSON.parse(text) : null;
      } catch (err) {
        console.error('❌ JSON parse failed:', err);
        throw new Error('Invalid JSON response from server');
      }

      // ✅ Handle HTTP errors
      if (!response.ok) {
        throw new Error(data?.error || 'Registration failed');
      }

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
      const fileUri = `${FileSystem.documentDirectory}${channel}_channel.wav`;

      console.log(`📥 Downloading ${channel} channel...`);
      console.log(`📥 From: ${audioURL}`);
      console.log(`📥 To: ${fileUri}`);

      const downloadResumable = FileSystem.createDownloadResumable(
        audioURL,
        fileUri,
        {},
        (downloadProgress) => {
          const progress =
            downloadProgress.totalBytesWritten /
            downloadProgress.totalBytesExpectedToWrite;

          console.log(`📊 Progress: ${(progress * 100).toFixed(0)}%`);
        }
      );

      const result = await downloadResumable.downloadAsync();

      if (!result || !result.uri) {
        throw new Error('Download failed: No file URI');
      }

      console.log('✅ Downloaded to:', result.uri);

      return result.uri;

    } catch (error) {
      console.error('❌ Download error:', error);
      throw error;
    }
  }
}

export default new APIService();