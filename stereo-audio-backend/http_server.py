from flask import Flask, Response, send_file, stream_with_context
import subprocess
import os

class AudioServer:
    def __init__(self, host='0.0.0.0', port=8080):
        """
        HTTP server to stream audio using FFmpeg
        
        Args:
            host: Server host
            port: Server port
        """
        self.app = Flask(__name__)
        self.host = host
        self.port = port
        self.audio_dir = "audio_output"
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Define HTTP endpoints"""
        
        @self.app.route('/')
        def index():
            return """
            <html>
            <head><title>Stereo Audio Server</title></head>
            <body>
                <h1>🎵 Stereo Audio Server</h1>
                <p>Available endpoints:</p>
                <ul>
                    <li><a href="/audio/left">/audio/left</a> - Left channel (WAV)</li>
                    <li><a href="/audio/right">/audio/right</a> - Right channel (WAV)</li>
                </ul>
                <p>Server is ready for phone connections!</p>
            </body>
            </html>
            """
        
        @self.app.route('/audio/left')
        def stream_left():
            """Stream left channel"""
            return self._serve_audio('left_channel.wav')
        
        @self.app.route('/audio/right')
        def stream_right():
            """Stream right channel"""
            return self._serve_audio('right_channel.wav')
    
    def _serve_audio(self, filename):
        """
        Serve audio file
        
        For Phase 1, we just send the file.
        In Phase 2+, we'll add chunked streaming with FFmpeg.
        
        Args:
            filename: Audio file to serve
        """
        filepath = os.path.join(self.audio_dir, filename)
        
        if not os.path.exists(filepath):
            return f"❌ Error: {filename} not found", 404
        
        # Send the audio file
        # Phones will download and play it
        return send_file(
            filepath,
            mimetype='audio/wav',
            as_attachment=False,
            download_name=filename
        )
    
    def run(self):
        """Start the HTTP server"""
        print(f"🌐 Starting HTTP server on {self.host}:{self.port}")
        print(f"   Access from phones at: http://{self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, threaded=True, debug=False)


# Test the server
if __name__ == "__main__":
    server = AudioServer(port=8080)
    server.run()