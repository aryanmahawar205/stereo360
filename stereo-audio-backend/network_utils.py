import socket

def get_local_ip():
    """
    Get laptop's local IP address on the network
    
    Returns:
        str: IP address (e.g., "192.168.1.5")
    """
    try:
        # Create a socket to determine the local IP
        # This doesn't actually connect, just determines routing
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # Google DNS
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception as e:
        print(f"⚠️  Could not determine IP: {e}")
        return "127.0.0.1"  # Fallback to localhost

# Test it
if __name__ == "__main__":
    ip = get_local_ip()
    print(f"Your laptop's IP: {ip}")
    print(f"Make sure your phones are on the same WiFi network!")