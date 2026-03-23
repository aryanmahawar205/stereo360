import os

def is_codespaces():
    """Check if running in GitHub Codespaces"""
    return os.getenv('CODESPACES') == 'true'

def get_codespace_name():
    """Get the codespace name"""
    return os.getenv('CODESPACE_NAME', '')

def get_forwarded_url(port):
    """
    Get the public forwarded URL for a port in Codespaces
    
    Args:
        port: Port number (e.g., 8080)
    
    Returns:
        Public URL like https://xyz-8080.app.github.dev
    """
    if not is_codespaces():
        return None
    
    codespace_name = get_codespace_name()
    
    # Codespaces URL format
    url = f"https://{codespace_name}-{port}.app.github.dev"
    
    return url

def get_connection_info():
    """
    Get connection info for QR code
    
    Returns:
        dict with connection details
    """
    if is_codespaces():
        # Running in Codespaces - use forwarded URLs
        http_url = get_forwarded_url(8080)
        
        # For MQTT, use public broker
        mqtt_broker = "broker.hivemq.com"
        mqtt_port = 1883
        
        print("🌐 Running in GitHub Codespaces")
        print(f"   HTTP URL: {http_url}")
        print(f"   MQTT Broker: {mqtt_broker}:{mqtt_port} (public)")
        
        return {
            'http_url': http_url,
            'mqtt_broker': mqtt_broker,
            'mqtt_port': mqtt_port,
            'is_codespaces': True
        }
    else:
        # Running locally - use local IP
        from network_utils import get_local_ip
        ip = get_local_ip()
        
        return {
            'http_url': f"http://{ip}:8080",
            'mqtt_broker': ip,
            'mqtt_port': 1883,
            'is_codespaces': False
        }

if __name__ == "__main__":
    info = get_connection_info()
    print("\n📋 Connection Info:")
    for key, value in info.items():
        print(f"   {key}: {value}")