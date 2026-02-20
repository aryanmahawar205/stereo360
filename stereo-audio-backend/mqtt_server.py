import paho.mqtt.client as mqtt
import json
import time
from datetime import datetime

class MQTTControlServer:
    def __init__(self, broker_address="localhost", broker_port=1883):
        """
        MQTT server for controlling audio playback
        
        Topics:
        - control/play: Start playback
        - control/pause: Pause playback
        - control/seek: Seek to position
        - control/speed: Change playback speed
        """
        self.broker_address = broker_address
        self.broker_port = broker_port
        
        # Create MQTT client
        self.client = mqtt.Client(client_id="audio_control_server")
        
        # Set up callbacks
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        
        # Connect to broker
        print(f"🔌 Connecting to MQTT broker at {broker_address}:{broker_port}...")
        self.client.connect(broker_address, broker_port, keepalive=60)
        
        # Start network loop in background
        self.client.loop_start()
        time.sleep(1)
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback when connected to broker"""
        if rc == 0:
            print("✅ MQTT Control Server connected!")
            # Subscribe to status updates from phones
            self.client.subscribe("status/#")
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def _on_message(self, client, userdata, msg):
        """Callback when message received (from phones)"""
        print(f"📥 Received: {msg.topic} → {msg.payload.decode()}")
    
    def publish_play(self, timestamp=None):
        """
        Send PLAY command to all devices
        
        Args:
            timestamp: Unix timestamp when to start (for sync)
        """
        if timestamp is None:
            timestamp = time.time()
        
        message = {
            "command": "play",
            "timestamp": timestamp
        }
        
        self.client.publish("control/play", json.dumps(message), qos=1)
        print(f"📤 Sent PLAY command (timestamp: {timestamp})")
    
    def publish_pause(self):
        """Send PAUSE command to all devices"""
        message = {
            "command": "pause",
            "timestamp": time.time()
        }
        
        self.client.publish("control/pause", json.dumps(message), qos=1)
        print(f"📤 Sent PAUSE command")
    
    def publish_seek(self, position_ms):
        """
        Seek to position in audio
        
        Args:
            position_ms: Position in milliseconds
        """
        message = {
            "command": "seek",
            "position_ms": position_ms,
            "timestamp": time.time()
        }
        
        self.client.publish("control/seek", json.dumps(message), qos=1)
        print(f"📤 Sent SEEK command (position: {position_ms}ms)")
    
    def publish_speed(self, speed):
        """
        Change playback speed
        
        Args:
            speed: Playback rate (0.5 = half speed, 2.0 = double speed)
        """
        message = {
            "command": "speed",
            "speed": speed,
            "timestamp": time.time()
        }
        
        self.client.publish("control/speed", json.dumps(message), qos=1)
        print(f"📤 Sent SPEED command (rate: {speed}x)")
    
    def disconnect(self):
        """Clean disconnect"""
        self.client.loop_stop()
        self.client.disconnect()
        print("👋 MQTT server disconnected")


# Test the MQTT server
if __name__ == "__main__":
    print("="*60)
    print("🎵 MQTT Control Server Test")
    print("="*60)
    
    # Create server
    mqtt_server = MQTTControlServer()
    
    # Interactive control
    print("\nCommands:")
    print("  p - Play")
    print("  s - Pause (stop)")
    print("  f - Seek forward 10s")
    print("  b - Seek backward 10s")
    print("  + - Speed up (1.5x)")
    print("  - - Slow down (0.5x)")
    print("  q - Quit")
    
    position = 0
    
    try:
        while True:
            cmd = input("\nEnter command: ").strip().lower()
            
            if cmd == 'p':
                mqtt_server.publish_play()
            elif cmd == 's':
                mqtt_server.publish_pause()
            elif cmd == 'f':
                position += 10000
                mqtt_server.publish_seek(position)
            elif cmd == 'b':
                position = max(0, position - 10000)
                mqtt_server.publish_seek(position)
            elif cmd == '+':
                mqtt_server.publish_speed(1.5)
            elif cmd == '-':
                mqtt_server.publish_speed(0.5)
            elif cmd == 'q':
                break
            else:
                print("Unknown command")
    
    except KeyboardInterrupt:
        print("\n")
    
    finally:
        mqtt_server.disconnect()