import mqtt from 'mqtt';

class MQTTService {
  constructor() {
    this.client = null;
    this.connected = false;
    this.messageHandlers = {};
  }

  connect(ip, port = 1883) {
    return new Promise((resolve, reject) => {
      const brokerURL = `mqtt://${ip}:${port}`;
      console.log('Connecting to MQTT:', brokerURL);

      this.client = mqtt.connect(brokerURL, {
        clientId: `phone_${Math.random().toString(16).substr(2, 8)}`,
        clean: true,
        reconnectPeriod: 1000,
      });

      this.client.on('connect', () => {
        console.log('✅ MQTT Connected!');
        this.connected = true;
        
        // Subscribe to control topics
        this.client.subscribe('control/#', (err) => {
          if (err) {
            console.error('Subscribe error:', err);
          } else {
            console.log('Subscribed to control/*');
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
          
          // Call registered handler
          if (this.messageHandlers[topic]) {
            this.messageHandlers[topic](data);
          }
        } catch (error) {
          console.error('MQTT message parse error:', error);
        }
      });

      this.client.on('close', () => {
        console.log('MQTT connection closed');
        this.connected = false;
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

    this.client.publish(topic, JSON.stringify(message));
  }

  disconnect() {
    if (this.client) {
      this.client.end();
      this.connected = false;
    }
  }
}

export default new MQTTService();