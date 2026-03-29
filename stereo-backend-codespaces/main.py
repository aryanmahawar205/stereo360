import os
from qr_generator import QRGenerator
from ffmpeg_processor import FFmpegProcessor
from http_server import AudioServer
from mqtt_server import MQTTControlServer
from models import init_db
from codespaces_utils import get_connection_info
import threading
import time

def main():
    print("\n" + "="*70)
    print("🎵 STEREO AUDIO SYNC SYSTEM - Phase 2 (Codespaces)")
    print("="*70 + "\n")
    
    # Step 0: Initialize database
    print("[0/6] Initializing database...")
    init_db()
    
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
    qr_gen = QRGenerator()
    connection_data = qr_gen.generate_qr_terminal()
    
    # Step 3: Start HTTP server
    print("[3/6] Starting HTTP audio server...")
    http_server = AudioServer(port=8080)
    http_thread = threading.Thread(target=http_server.run, daemon=True)
    http_thread.start()
    time.sleep(2)
    
    # Step 4: Start MQTT server
    print("[4/6] Starting MQTT control server...")
    mqtt_server = MQTTControlServer()
    
    # Step 5: Ready!
    print("[5/6] ✅ SYSTEM READY!")
    print("="*70)
    print("\n📱 PHONE INSTRUCTIONS:")
    print("   1. Open Expo Go app and scan QR code")
    print("   2. App will auto-register and download audio")
    print("   3. Wait for both phones to connect")
    print("   4. Use controls to play/pause")
    
    print(f"\n💻 SERVER INFO:")
    conn_info = get_connection_info()
    if conn_info['is_codespaces']:
        print(f"   HTTP URL: {connection_data['http_url']}")
        print(f"   MQTT: {connection_data['mqtt_broker']}:{connection_data['mqtt_port']}")
        print(f"   ⚠️  Make sure port 8080 is PUBLIC in Codespaces Ports panel!")
    else:
        print(f"   HTTP: {connection_data['http_url']}")
        print(f"   MQTT: {connection_data['mqtt_broker']}:{connection_data['mqtt_port']}")
    
    print("\n🎮 CONTROL COMMANDS:")
    print("   p - Play")
    print("   s - Pause")
    print("   q - Quit")
    print("\n" + "="*70)
    print("[6/6] Ready for connections!")
    print("="*70 + "\n")

    if os.getenv('NO_INTERACTIVE') == '1':
        print('🛠️ Running in NO_INTERACTIVE mode, skipping command loop.')
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            print("\n👋 Shutting down...")
            mqtt_server.disconnect()
        return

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