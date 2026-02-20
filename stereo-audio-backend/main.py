from qr_generator import QRGenerator
from network_utils import get_local_ip
from ffmpeg_processor import FFmpegProcessor
from http_server import AudioServer
from mqtt_server import MQTTControlServer
from models import init_db
import threading
import time

def main():
    print("\n" + "="*70)
    print("🎵 STEREO AUDIO SYNC SYSTEM - Phase 2")
    print("="*70 + "\n")
    
    # Step 0: Initialize database
    print("[0/6] Initializing database...")
    init_db()
    print("✅ Database ready!\n")
    
    # Step 1: Process audio
    print("[1/6] Processing audio file with FFmpeg...")
    try:
        processor = FFmpegProcessor("audio_input/test_song.mp3")
        left_path, right_path = processor.split_channels()
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        return
    
    # Step 2: Generate QR code
    print("[2/6] Generating QR code...")
    qr_gen = QRGenerator(http_port=8080, mqtt_port=1883)
    connection_info = qr_gen.generate_qr_terminal()
    
    # Step 3: Start HTTP server
    print("[3/6] Starting HTTP audio server...")
    http_server = AudioServer(port=8080)
    http_thread = threading.Thread(target=http_server.run, daemon=True)
    http_thread.start()
    time.sleep(2)
    
    # Step 4: Start MQTT server
    print("[4/6] Starting MQTT control server...")
    mqtt_server = MQTTControlServer()
    print("✅ MQTT server ready!\n")
    
    # Step 5: Ready!
    print("[5/6] ✅ SYSTEM READY!")
    print("="*70)
    print("\n📱 PHONE INSTRUCTIONS:")
    print("   1. Open app and scan QR code")
    print("   2. App will auto-register and download audio")
    print("   3. Wait for both phones to connect")
    print("   4. Use controls to play/pause")
    
    print(f"\n💻 SERVER INFO:")
    print(f"   HTTP: http://{connection_info['ip']}:{connection_info['http_port']}")
    print(f"   MQTT: mqtt://{connection_info['ip']}:{connection_info['mqtt_port']}")
    
    print("\n🎮 CONTROL COMMANDS:")
    print("   p - Play")
    print("   s - Pause")
    print("   q - Quit")
    
    print("\n" + "="*70)
    print("[6/6] Ready for connections!")
    print("="*70 + "\n")
    
    # Interactive control loop
    try:
        while True:
            cmd = input("Command (p/s/q): ").strip().lower()
            
            if cmd == 'p':
                mqtt_server.publish_play()
            elif cmd == 's':
                mqtt_server.publish_pause()
            elif cmd == 'q':
                break
            else:
                print("Commands: p=play, s=pause, q=quit")
    
    except KeyboardInterrupt:
        print("\n")
    
    finally:
        print("\n👋 Shutting down...")
        mqtt_server.disconnect()

if __name__ == "__main__":
    main()