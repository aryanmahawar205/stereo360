from qr_generator import QRGenerator
from network_utils import get_local_ip
from ffmpeg_processor import FFmpegProcessor  # ← Changed from audio_processor
from http_server import AudioServer
import threading
import time

def main():
    print("\n" + "="*70)
    print("🎵 STEREO AUDIO SYNC SYSTEM - Phase 1 (with FFmpeg)")
    print("="*70 + "\n")
    
    # Step 1: Process audio with FFmpeg
    print("[1/4] Processing audio file with FFmpeg...")
    try:
        processor = FFmpegProcessor("audio_input/test_song.mp3")
        left_path, right_path = processor.split_channels()
    except FileNotFoundError:
        print("\n❌ ERROR: audio_input/test_song.mp3 not found!")
        print("   Please add a stereo audio file to the audio_input folder.\n")
        return
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        return
    
    # Step 2: Generate QR code
    print("[2/4] Generating QR code...")
    qr_gen = QRGenerator(http_port=8080, mqtt_port=1883)
    connection_info = qr_gen.generate_qr_terminal()
    
    # Step 3: Start HTTP server
    print("[3/4] Starting HTTP audio server...")
    server = AudioServer(port=8080)
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()
    time.sleep(2)
    
    # Step 4: Ready!
    print("[4/4] ✅ SYSTEM READY!")
    print("="*70)
    print("\n📱 INSTRUCTIONS FOR PHONES:")
    print("   1. Ensure phones are on same WiFi as laptop")
    print("   2. Scan QR code with React Native app")
    print("   3. Phone 1 → Left channel")
    print("   4. Phone 2 → Right channel")
    
    print(f"\n💻 TEST IN BROWSER:")
    print(f"   http://{connection_info['ip']}:{connection_info['http_port']}")
    
    print("\n🎧 AUDIO FILES CREATED:")
    print(f"   Left:  {left_path}")
    print(f"   Right: {right_path}")
    
    print("\n" + "="*70)
    print("Press Ctrl+C to stop the server")
    print("="*70 + "\n")
    
    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")

if __name__ == "__main__":
    main()