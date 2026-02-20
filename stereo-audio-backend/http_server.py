from flask import Flask, Response, send_file, request, jsonify
from models import Device, get_db
import os

class AudioServer:
    def __init__(self, host='0.0.0.0', port=8080):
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
                <h2>Connected Devices:</h2>
                <div id="devices">Loading...</div>
                <script>
                    fetch('/api/devices')
                        .then(r => r.json())
                        .then(data => {
                            document.getElementById('devices').innerHTML = 
                                data.devices.map(d => 
                                    `<p>${d.device_name} (${d.channel}) - ${d.ip_address}</p>`
                                ).join('');
                        });
                </script>
            </body>
            </html>
            """
        
        @self.app.route('/api/register', methods=['POST'])
        def register_device():
            """
            Register a new device and assign channel
            
            Request: {"device_name": "Aryan's iPhone", "ip_address": "192.168.1.10"}
            Response: {"channel": "left", "device_id": 1}
            """
            data = request.json
            device_name = data.get('device_name', 'Unknown Device')
            ip_address = data.get('ip_address') or request.remote_addr
            
            db = get_db()
            try:
                # Check if device already registered
                existing = db.query(Device).filter_by(ip_address=ip_address).first()
                if existing:
                    print(f"📱 Device reconnected: {existing.device_name}")
                    return jsonify({
                        'channel': existing.channel,
                        'device_id': existing.id,
                        'message': 'Welcome back!'
                    })
                
                # Count existing devices
                device_count = db.query(Device).count()
                
                # Assign channel
                if device_count == 0:
                    channel = 'left'
                elif device_count == 1:
                    channel = 'right'
                else:
                    return jsonify({'error': 'Max 2 devices allowed'}), 400
                
                # Create new device
                device = Device(
                    ip_address=ip_address,
                    device_name=device_name,
                    channel=channel
                )
                db.add(device)
                db.commit()
                
                print(f"✅ Registered: {device_name} → {channel} channel")
                
                return jsonify({
                    'channel': channel,
                    'device_id': device.id,
                    'message': f'You are the {channel} speaker!'
                })
                
            finally:
                db.close()
        
        @self.app.route('/api/devices', methods=['GET'])
        def list_devices():
            """Get all connected devices"""
            db = get_db()
            try:
                devices = db.query(Device).all()
                return jsonify({
                    'devices': [d.to_dict() for d in devices],
                    'count': len(devices)
                })
            finally:
                db.close()
        
        @self.app.route('/audio/<channel>')
        def stream_audio(channel):
            """
            Stream audio based on channel
            
            /audio/left  → left_channel.wav
            /audio/right → right_channel.wav
            """
            if channel not in ['left', 'right']:
                return "Invalid channel", 400
            
            filename = f"{channel}_channel.wav"
            filepath = os.path.join(self.audio_dir, filename)
            
            if not os.path.exists(filepath):
                return f"❌ Error: {filename} not found", 404
            
            return send_file(filepath, mimetype='audio/wav')
    
    def run(self):
        """Start the HTTP server"""
        print(f"🌐 Starting HTTP server on {self.host}:{self.port}")
        self.app.run(host=self.host, port=self.port, threaded=True, debug=False)