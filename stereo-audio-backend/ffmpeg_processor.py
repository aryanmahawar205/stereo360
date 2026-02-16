import subprocess
import os
import json

class FFmpegProcessor:
    def __init__(self, input_file):
        """
        Initialize FFmpeg processor
        
        Args:
            input_file: Path to stereo audio file
        """
        self.input_file = input_file
        self.output_dir = "audio_output"
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Verify FFmpeg is installed
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            print("✅ FFmpeg found!")
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError("❌ FFmpeg not installed! Install with: brew install ffmpeg")
        
        # Get audio info
        self._get_audio_info()
    
    def _get_audio_info(self):
        """
        Get audio file information using FFprobe (comes with FFmpeg)
        """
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
            
            # Get audio stream info
            audio_stream = data['streams'][0]
            
            self.channels = audio_stream.get('channels', 0)
            self.sample_rate = audio_stream.get('sample_rate', 'unknown')
            self.duration = float(audio_stream.get('duration', 0))
            
            print(f"\n📊 Audio File Info:")
            print(f"   File: {os.path.basename(self.input_file)}")
            print(f"   Channels: {self.channels}")
            print(f"   Sample Rate: {self.sample_rate} Hz")
            print(f"   Duration: {self.duration:.2f} seconds")
            
            # Verify stereo
            if self.channels != 2:
                raise ValueError(f"❌ Audio must be stereo! Got {self.channels} channels")
            
            print(f"   ✅ Stereo confirmed!\n")
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Error reading audio file: {e}")
            raise
    
    def split_channels(self):
        """
        Split stereo audio into left and right channels using FFmpeg
        
        This is MUCH faster than pydub!
        
        Returns:
            tuple: (left_path, right_path)
        """
        left_path = os.path.join(self.output_dir, "left_channel.wav")
        right_path = os.path.join(self.output_dir, "right_channel.wav")
        
        print("🔧 Splitting stereo channels with FFmpeg...")
        
        # FFmpeg command to extract left channel
        # -i: input file
        # -map_channel: map specific channel (0.0.0 = file 0, stream 0, channel 0)
        # -y: overwrite output
        left_cmd = [
            'ffmpeg',
            '-i', self.input_file,
            '-map_channel', '0.0.0',  # Extract left channel (channel 0)
            '-y',
            left_path
        ]
        
        # FFmpeg command to extract right channel
        right_cmd = [
            'ffmpeg',
            '-i', self.input_file,
            '-map_channel', '0.0.1',  # Extract right channel (channel 1)
            '-y',
            right_path
        ]
        
        try:
            # Run FFmpeg for left channel
            print("   Processing left channel...")
            subprocess.run(left_cmd, 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            
            # Run FFmpeg for right channel
            print("   Processing right channel...")
            subprocess.run(right_cmd, 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            
            print(f"\n✅ Channels split successfully!")
            print(f"   Left:  {left_path}")
            print(f"   Right: {right_path}\n")
            
            return left_path, right_path
            
        except subprocess.CalledProcessError as e:
            print(f"❌ FFmpeg error: {e}")
            raise
    
    def convert_to_format(self, input_file, output_file, format='wav', 
                         sample_rate=44100, bitrate='192k'):
        """
        Convert audio to specific format (useful for optimization)
        
        Args:
            input_file: Input audio path
            output_file: Output audio path
            format: Output format (wav, mp3, etc.)
            sample_rate: Target sample rate
            bitrate: Target bitrate (for compressed formats)
        """
        cmd = [
            'ffmpeg',
            '-i', input_file,
            '-ar', str(sample_rate),  # Sample rate
            '-ab', bitrate,           # Bitrate
            '-y',
            output_file
        ]
        
        print(f"🔄 Converting to {format}...")
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(f"✅ Converted: {output_file}")
        
        return output_file


# Test the processor
if __name__ == "__main__":
    # Test with your audio file
    processor = FFmpegProcessor("audio_input/test_audio_1.mp3")
    
    # Split channels
    left_path, right_path = processor.split_channels()
    
    print("🎉 Done! You can now play these files:")
    print(f"   Left:  {left_path}")
    print(f"   Right: {right_path}")