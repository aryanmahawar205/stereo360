import mqtt from 'mqtt';

class MQTTService {
  constructor() {
    this.client = null;
    this.connected = false;
    this.messageHandlers = {};
  }

  connect(broker, port = 1883) {
    return new Promise((resolve, reject) => {
      // In Expo/React Native, raw TCP MQTT is not available; use WebSockets.
      const wsPort = port === 1883 ? 8000 : port; // fallback to HiveMQ WS port for default
      const protocol = wsPort === 8884 ? 'wss' : 'ws';
      const brokerURL = `${protocol}://${broker}:${wsPort}/mqtt`;
      console.log('Connecting to MQTT (WebSocket):', brokerURL);

      this.client = mqtt.connect(brokerURL, {
        clientId: `phone_${Math.random().toString(16).substr(2, 8)}`,
        clean: true,
        reconnectPeriod: 1000,
        connectTimeout: 10000,
      });

      this.client.on('connect', () => {
        console.log('✅ MQTT Connected!');
        this.connected = true;
        
        // Subscribe to control topics (with stereo360 prefix for public broker)
        this.client.subscribe('stereo360/control/#', (err) => {
          if (err) {
            console.error('Subscribe error:', err);
          } else {
            console.log('Subscribed to stereo360/control/*');
          }
        });
        
        resolve();
      });

      this.client.on('error', (error) => {
        console.error('MQTT Error:', error);
        reject(error);
      });

      this.client.on('message', (topic, message) => {
        try {
          const data = JSON.parse(message.toString());
          console.log(`📥 MQTT: ${topic}`, data);
          
          // Remove prefix and call handler
          const shortTopic = topic.replace('stereo360/', '');
          if (this.messageHandlers[shortTopic]) {
            this.messageHandlers[shortTopic](data);
          }
        } catch (error) {
          console.error('MQTT message parse error:', error);
        }
      });

      this.client.on('close', () => {
        console.log('MQTT connection closed: socket closed or broker disconnected');
        this.connected = false;
      });

      this.client.on('offline', () => {
        console.warn('MQTT offline event: network unavailable or broker unreachable');
      });

      this.client.on('reconnect', () => {
        console.log('MQTT reconnect attempt');
      });
    });
  }

  subscribe(topic, handler) {
    this.messageHandlers[topic] = handler;
  }

  publish(topic, message) {
    if (!this.connected) {
      console.error('MQTT not connected');
      return;
    }

    const fullTopic = `stereo360/${topic}`;
    this.client.publish(fullTopic, JSON.stringify(message));
  }

  disconnect() {
    if (this.client) {
      this.client.end();
      this.connected = false;
    }
  }
}

export default new MQTTService();