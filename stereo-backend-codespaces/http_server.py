from flask import Flask, Response, send_file, request, jsonify
from models import Device, get_db
from codespaces_utils import is_codespaces
import os

class AudioServer:
    def __init__(self, port=8080):
        self.app = Flask(__name__)
        self.host = '0.0.0.0'
        self.port = port
        self.audio_dir = "audio_output"
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Define HTTP endpoints"""

        @self.app.before_request
        def log_request_info():
            print(f"➡️ Request: {request.method} {request.path} from {request.remote_addr}")
            print(f"   Headers: {dict(request.headers)}")
            if request.data:
                print(f"   Body: {request.get_data(as_text=True)}")

        @self.app.after_request
        def log_response_info(response):
            print(f"⬅️ Response for {request.path}: {response.status_code}")
            return response
        
        @self.app.route('/')
        def index():
            env = "GitHub Codespaces" if is_codespaces() else "Local"
            return f"""
            <html>
            <head><title>Stereo Audio Server</title></head>
            <body>
                <h1>🎵 Stereo Audio Server</h1>
                <p>Environment: {env}</p>
                <h2>Connected Devices:</h2>
                <div id="devices">Loading...</div>
                <script>
                    fetch('/api/devices')
                        .then(r => r.json())
                        .then(data => {{
                            document.getElementById('devices').innerHTML = 
                                data.devices.map(d => 
                                    `<p>${{d.device_name}} (${{d.channel}}) - ${{d.ip_address}}</p>`
                                ).join('');
                        }})
                        .catch(err => {{
                            document.getElementById('devices').innerHTML = "❌ Error loading devices";
                            console.error(err);
                        }});
                </script>
            </body>
            </html>
            """
        
        @self.app.route('/api/register', methods=['POST'])
        def register_device():
            """Register device and assign channel"""
            try:
                # ✅ SAFE JSON parsing (prevents crash)
                data = request.get_json(silent=True) or {}

                print("📥 Incoming register request:", data)

                device_name = data.get('device_name', 'Unknown Device')
                device_id = data.get('device_id') or request.remote_addr
                ip_address = data.get('ip_address') or request.remote_addr
                
                db = get_db()
                try:
                    existing = db.query(Device).filter_by(device_id=device_id).first()
                    if existing:
                        print(f"📱 Device reconnected: {existing.device_name}")
                        return jsonify({
                            'channel': existing.channel,
                            'device_id': existing.device_id,
                            'message': 'Welcome back!'
                        })
                    
                    device_count = db.query(Device).count()
                    
                    if device_count == 0:
                        channel = 'left'
                    elif device_count == 1:
                        channel = 'right'
                    else:
                        return jsonify({'error': 'Max 2 devices allowed'}), 400
                    
                    device = Device(
                        device_id=device_id,
                        ip_address=ip_address,
                        device_name=device_name,
                        channel=channel
                    )
                    db.add(device)
                    db.commit()
                    
                    print(f"✅ Registered: {device_name} → {channel} channel")
                    
                    return jsonify({
                        'channel': channel,
                        'device_id': device.device_id,
                        'message': f'You are the {channel} speaker!'
                    })
                    
                finally:
                    db.close()

            except Exception as e:
                # ✅ VERY IMPORTANT: prevents empty response
                print("❌ SERVER ERROR in /api/register:", str(e))
                return jsonify({
                    'error': 'Internal server error',
                    'details': str(e)
                }), 500
        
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
            except Exception as e:
                print("❌ SERVER ERROR in /api/devices:", str(e))
                return jsonify({'error': str(e)}), 500
            finally:
                db.close()
        
        @self.app.route('/audio/<channel>')
        def stream_audio(channel):
            """Stream audio file"""
            try:
                if channel not in ['left', 'right']:
                    return jsonify({'error': 'Invalid channel'}), 400
                
                filename = f"{channel}_channel.wav"
                filepath = os.path.join(self.audio_dir, filename)
                
                if not os.path.exists(filepath):
                    print(f"❌ File not found: {filepath}")
                    return jsonify({'error': f'{filename} not found'}), 404
                
                return send_file(filepath, mimetype='audio/wav')

            except Exception as e:
                print("❌ SERVER ERROR in /audio:", str(e))
                return jsonify({'error': str(e)}), 500
    
    def run(self):
        """Start the HTTP server"""
        if is_codespaces():
            print(f"🌐 Starting HTTP server in Codespaces on port {self.port}")
            print(f"   Codespaces will create public forwarded URL automatically")
        else:
            print(f"🌐 Starting HTTP server on {self.host}:{self.port}")
        
        self.app.run(host=self.host, port=self.port, threaded=True, debug=False)