import socket
import urllib.request

def get_network_ip():
    """
    Returns an identifier IP for the environment:
    1. First tries to get local IP inside the VM.
    2. If that’s just a private network, gets the public IP.
    """
    # Attempt local IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = None

    # Check if local IP is private (10.x.x.x, 172.16-31.x.x, 192.168.x.x)
    if local_ip and not local_ip.startswith(("10.", "172.", "192.168.")):
        return local_ip

    # Fallback: public IP
    try:
        public_ip = urllib.request.urlopen("https://api.ipify.org").read().decode("utf8")
        return public_ip
    except Exception:
        return local_ip or "unknown"

if __name__ == "__main__":
    ip = get_network_ip()
    print("Network IP identifier:", ip)

    '''

    Ah! Now I fully get it — thanks for clarifying. You cannot run anything locally, yet you want two devices on the same “network” for your app to communicate.

That means you cannot rely on LAN IPs at all, because Firebase runs in the cloud and cannot see your local network. You need to simulate a “shared network” using Firebase itself. Basically, Firebase becomes the “network” that both devices connect to, and all mapping happens in the cloud.

Here’s how we can do it:

Step 1: Use Firebase Realtime Database or Firestore as the “shared network”

Both devices connect to Firebase.

Each device writes its “session” or “device ID” to Firebase.

Firebase acts as the middleman, so devices can discover each other.

Example schema:

sessions/
    device1_id:
        status: online
        last_seen: 2026-02-27T12:00:00Z
    device2_id:
        status: online
        last_seen: 2026-02-27T12:01:00Z
Step 2: Each device registers itself

Python example (Firebase Admin SDK):

import firebase_admin
from firebase_admin import credentials, firestore
import uuid
from datetime import datetime

# Initialize Firebase
cred = credentials.Certificate("path/to/serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# Each device gets a unique ID
device_id = str(uuid.uuid4())

# Register in Firestore
def register_device():
    db.collection("sessions").document(device_id).set({
        "status": "online",
        "last_seen": datetime.utcnow().isoformat()
    })

register_device()
print(f"Device registered with ID: {device_id}")
Step 3: Devices discover each other via Firebase
def get_online_devices():
    devices = db.collection("sessions").where("status", "==", "online").stream()
    return [d.id for d in devices]

print("Online devices:", get_online_devices())

Both devices can now see each other in Firebase.

No local network or LAN IP is needed.

Firebase acts as the “bridge” between devices.

Step 4: Sending messages between devices

You can use the same database:

# Device 1 sends a message to Device 2
db.collection("messages").add({
    "from": device1_id,
    "to": device2_id,
    "message": "Hello!",
    "timestamp": datetime.utcnow().isoformat()
})

# Device 2 listens for messages
for msg in db.collection("messages").where("to", "==", device2_id).stream():
    print(msg.to_dict())
✅ Key Points

Firebase replaces your LAN — no local IP mapping is possible.

Both devices must connect to Firebase, not each other directly.

You can simulate sessions, device discovery, and messaging entirely in the cloud.

Works even if you cannot run anything locally.

If you want, I can write a full ready-to-run Python example that:

Lets two devices “connect” via Firebase,

Detect each other,

Exchange messages in real-time,

All without any local server.

Do you want me to do that?

actually u know what, there will be a qr code, which the other device scans and gets connected, so can this be possible with the approach u mentioned?

Yes — absolutely! ✅ Using a QR code fits perfectly with the Firebase “shared network” approach, and you don’t need any local server at all. Here’s how it can work:

How it works conceptually

Device A (the “host”) creates a session in Firebase.

Firebase generates a unique session ID (e.g., a UUID).

Device A stores that session in Firestore/Realtime DB.

Device A generates a QR code containing the session ID.

Device B scans the QR code.

It reads the session ID from the QR.

It connects to the same Firebase session using that ID.

Both devices now share the same session in Firebase, and can exchange data:

Device discovery

Real-time messages

State synchronization

This completely simulates a LAN connection over the cloud, without requiring local IPs.

Step 1: Generate a session and QR code (Device A)
import uuid
import qrcode
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime

# Firebase init
cred = credentials.Certificate("path/to/serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# Generate a unique session ID
session_id = str(uuid.uuid4())

# Save session in Firebase
db.collection("sessions").document(session_id).set({
    "host_online": True,
    "created_at": datetime.utcnow().isoformat()
})

# Generate QR code containing the session ID
qr = qrcode.QRCode(version=1, box_size=10, border=5)
qr.add_data(session_id)
qr.make(fit=True)
img = qr.make_image(fill="black", back_color="white")
img.save("session_qr.png")

print(f"Session created: {session_id}")
print("QR code saved as session_qr.png")

This creates a QR code image that Device B can scan.

The QR code just contains the session_id.

Step 2: Device B scans the QR code and joins the session
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime

# Firebase init
cred = credentials.Certificate("path/to/serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# Suppose the QR scanner reads this session ID:
session_id_from_qr = input("Enter scanned session ID: ")

# Join session in Firebase
db.collection("sessions").document(session_id_from_qr).update({
    "guest_online": True,
    "guest_last_seen": datetime.utcnow().isoformat()
})

print(f"Joined session {session_id_from_qr} successfully!")

Now both devices are in the same session in Firebase.

You can use Firestore to send messages or share state between the devices.

Step 3: Exchange messages or data
# Device A sends a message
db.collection("sessions").document(session_id).collection("messages").add({
    "from": "host",
    "message": "Hello, guest!",
    "timestamp": datetime.utcnow().isoformat()
})

# Device B listens for messages
msgs = db.collection("sessions").document(session_id_from_qr).collection("messages").stream()
for msg in msgs:
    print(msg.to_dict())

Both devices can now communicate through Firebase, just like a LAN network.

✅ Advantages of this approach

Works entirely on Firebase, no local server required.

The QR code allows instant connection between devices.

You can expand to real-time updates, file sharing, or game sync.

Works even if you cannot run anything locally.

'''