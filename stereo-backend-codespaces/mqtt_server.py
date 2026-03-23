import paho.mqtt.client as mqtt
import json
import time
from codespaces_utils import get_connection_info

class MQTTControlServer:
    def __init__(self):
        """MQTT server for controlling audio playback"""
        conn_info = get_connection_info()
        self.broker_address = conn_info['mqtt_broker']
        self.broker_port = conn_info['mqtt_port']
        
        self.client = mqtt.Client(client_id="audio_control_server")
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        
        print(f"🔌 Connecting to MQTT broker at {self.broker_address}:{self.broker_port}...")
        try:
            self.client.connect(self.broker_address, self.broker_port, keepalive=60)
            self.client.loop_start()
            time.sleep(1)
        except Exception as e:
            print(f"❌ MQTT connection failed: {e}")
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback when connected to broker"""
        if rc == 0:
            print("✅ MQTT Control Server connected!")
            self.client.subscribe("stereo360/status/#")
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def _on_message(self, client, userdata, msg):
        """Callback when message received"""
        print(f"📥 Received: {msg.topic} → {msg.payload.decode()}")
    
    def publish_play(self, timestamp=None):
        """Send PLAY command"""
        if timestamp is None:
            timestamp = time.time()
        
        message = {"command": "play", "timestamp": timestamp}
        self.client.publish("stereo360/control/play", json.dumps(message), qos=1)
        print(f"📤 Sent PLAY command")
    
    def publish_pause(self):
        """Send PAUSE command"""
        message = {"command": "pause", "timestamp": time.time()}
        self.client.publish("stereo360/control/pause", json.dumps(message), qos=1)
        print(f"📤 Sent PAUSE command")
    
    def publish_seek(self, position_ms):
        """Seek to position"""
        message = {"command": "seek", "position_ms": position_ms, "timestamp": time.time()}
        self.client.publish("stereo360/control/seek", json.dumps(message), qos=1)
        print(f"📤 Sent SEEK command (position: {position_ms}ms)")
    
    def publish_speed(self, speed):
        """Change playback speed"""
        message = {"command": "speed", "speed": speed, "timestamp": time.time()}
        self.client.publish("stereo360/control/speed", json.dumps(message), qos=1)
        print(f"📤 Sent SPEED command (rate: {speed}x)")
    
    def disconnect(self):
        """Clean disconnect"""
        self.client.loop_stop()
        self.client.disconnect()
        print("👋 MQTT server disconnected")