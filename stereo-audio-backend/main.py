from qr_generator import QRGenerator
from network_utils import get_local_ip
from ffmpeg_processor import FFmpegProcessor
from http_server import AudioServer
from models import init_db
import threading
import time

def main():
    print("\n" + "="*70)
    print("🎵 STEREO AUDIO SYNC SYSTEM - Phase 1.5 (with Database)")
    print("="*70 + "\n")
    
    # Step 0: Initialize database
    print("[0/5] Initializing database...")
    init_db()
    print("✅ Database ready!\n")
    
    # Step 1: Process audio
    print("[1/5] Processing audio file with FFmpeg...")
    try:
        processor = FFmpegProcessor("audio_input/test_song.mp3")
        left_path, right_path = processor.split_channels()
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        return
    
    # Step 2: Generate QR code
    print("[2/5] Generating QR code...")
    qr_gen = QRGenerator(http_port=8080, mqtt_port=1883)
    connection_info = qr_gen.generate_qr_terminal()
    
    # Step 3: Start HTTP server
    print("[3/5] Starting HTTP audio server...")
    server = AudioServer(port=8080)
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()
    time.sleep(2)
    
    # Step 4: Ready!
    print("[4/5] ✅ SYSTEM READY!")
    print("="*70)
    print("\n📱 INSTRUCTIONS:")
    print("   1. Phones scan QR code")
    print("   2. App calls: POST /api/register")
    print("   3. First phone → left channel")
    print("   4. Second phone → right channel")
    
    print(f"\n💻 TEST ENDPOINTS:")
    print(f"   http://{connection_info['ip']}:{connection_info['http_port']}/")
    print(f"   http://{connection_info['ip']}:{connection_info['http_port']}/api/devices")
    
    print("\n" + "="*70)
    print("Press Ctrl+C to stop")
    print("="*70 + "\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")

if __name__ == "__main__":
    main()