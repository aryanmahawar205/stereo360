import qrcode
import json
from codespaces_utils import get_connection_info

class QRGenerator:
    def __init__(self):
        """Generate QR code with connection info"""
        self.connection_info = get_connection_info()
        
    def generate_connection_data(self):
        """Create connection info dictionary for QR code"""
        return {
            "http_url": self.connection_info['http_url'],
            "mqtt_broker": self.connection_info['mqtt_broker'],
            "mqtt_port": self.connection_info['mqtt_port'],
            "session_id": "default_session"
        }
    
    def generate_qr_terminal(self):
        """Display QR code in terminal"""
        connection_data = self.generate_connection_data()
        data = json.dumps(connection_data)
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        print("\n" + "="*60)
        print("📱 SCAN THIS QR CODE WITH YOUR PHONE")
        print("="*60)
        qr.print_ascii(invert=True)
        print("\n" + "="*60)
        print(f"Connection Info:")
        print(f"  HTTP URL: {connection_data['http_url']}")
        print(f"  MQTT Broker: {connection_data['mqtt_broker']}")
        print(f"  MQTT Port: {connection_data['mqtt_port']}")
        print("="*60 + "\n")
        
        return connection_data
    
    def generate_qr_image(self, filename="qr_code.png"):
        """Save QR code as image file"""
        connection_data = self.generate_connection_data()
        data = json.dumps(connection_data)
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filename)
        
        print(f"✅ QR code saved to {filename}")
        return filename

if __name__ == "__main__":
    generator = QRGenerator()
    generator.generate_qr_terminal()