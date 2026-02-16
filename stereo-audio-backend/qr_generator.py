import qrcode
import json
from network_utils import get_local_ip

class QRGenerator:
    def __init__(self, http_port=8080, mqtt_port=1883):
        """
        Generate QR code with connection info
        
        Args:
            http_port: Port for audio streaming
            mqtt_port: Port for MQTT control
        """
        self.ip = get_local_ip()
        self.http_port = http_port
        self.mqtt_port = mqtt_port
        
    def generate_connection_info(self):
        """
        Create connection info dictionary
        
        Returns:
            dict: Connection details
        """
        return {
            "ip": self.ip,
            "http_port": self.http_port,
            "mqtt_port": self.mqtt_port,
            "session_id": "default_session"  # We'll make this dynamic later
        }
    
    def generate_qr_terminal(self):
        """
        Display QR code in terminal (ASCII art)
        """
        connection_info = self.generate_connection_info()
        data = json.dumps(connection_info)
        
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        # Print to terminal
        print("\n" + "="*60)
        print("📱 SCAN THIS QR CODE WITH YOUR PHONE")
        print("="*60)
        qr.print_ascii(invert=True)
        print("\n" + "="*60)
        print(f"Connection Info:")
        print(f"  IP Address: {connection_info['ip']}")
        print(f"  HTTP Port:  {connection_info['http_port']}")
        print(f"  MQTT Port:  {connection_info['mqtt_port']}")
        print("="*60 + "\n")
        
        return connection_info
    
    def generate_qr_image(self, filename="qr_code.png"):
        """
        Save QR code as image file (optional, for prettier display)
        
        Args:
            filename: Output filename
        """
        connection_info = self.generate_connection_info()
        data = json.dumps(connection_info)
        
        # Create QR code image
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filename)
        
        print(f"✅ QR code saved to {filename}")
        return filename

# Test the QR generator
if __name__ == "__main__":
    generator = QRGenerator()
    
    # Show QR in terminal
    generator.generate_qr_terminal()
    
    # Also save as image (optional)
    generator.generate_qr_image()