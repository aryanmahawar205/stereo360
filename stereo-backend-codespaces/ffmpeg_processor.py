import subprocess
import os
import json

class FFmpegProcessor:
    def __init__(self, input_file):
        """Initialize FFmpeg processor"""
        self.input_file = input_file
        self.output_dir = "audio_output"
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Verify FFmpeg is installed
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            print("✅ FFmpeg found!")
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("❌ FFmpeg not installed! Install with: apt install ffmpeg")
        
        self._get_audio_info()
    
    def _get_audio_info(self):
        """Get audio file information using FFprobe"""
        if not os.path.exists(self.input_file):
            raise FileNotFoundError(f"❌ Audio file not found: {self.input_file}")
        
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams',
            self.input_file
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            
            if not data.get('streams'):
                raise ValueError(f"❌ No audio streams found in file.")
            
            audio_stream = data['streams'][0]
            
            self.channels = audio_stream.get('channels', 0)
            self.sample_rate = audio_stream.get('sample_rate', 'unknown')
            self.duration = float(audio_stream.get('duration', 0))
            
            print(f"\n📊 Audio File Info:")
            print(f"   File: {os.path.basename(self.input_file)}")
            print(f"   Channels: {self.channels}")
            print(f"   Sample Rate: {self.sample_rate} Hz")
            print(f"   Duration: {self.duration:.2f} seconds")
            
            if self.channels != 2:
                raise ValueError(f"❌ Audio must be stereo! Got {self.channels} channels")
            
            print(f"   ✅ Stereo confirmed!\n")
            
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"❌ FFprobe failed to read file.")
    
    def split_channels(self):
        """Split stereo audio into left and right channels"""
        left_path = os.path.join(self.output_dir, "left_channel.wav")
        right_path = os.path.join(self.output_dir, "right_channel.wav")
        
        print("🔧 Splitting stereo channels with FFmpeg...")
        
        left_cmd = [
            'ffmpeg',
            '-i', self.input_file,
            '-map_channel', '0.0.0',
            '-y',
            left_path
        ]
        
        right_cmd = [
            'ffmpeg',
            '-i', self.input_file,
            '-map_channel', '0.0.1',
            '-y',
            right_path
        ]
        
        try:
            print("   Processing left channel...")
            subprocess.run(left_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            
            print("   Processing right channel...")
            subprocess.run(right_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            
            print(f"\n✅ Channels split successfully!")
            print(f"   Left:  {left_path}")
            print(f"   Right: {right_path}\n")
            
            return left_path, right_path
            
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"❌ FFmpeg error: {e}")

if __name__ == "__main__":
    processor = FFmpegProcessor("audio_input/test_song.mp3")
    left_path, right_path = processor.split_channels()