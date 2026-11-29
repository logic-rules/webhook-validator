import sys
import requests

time = sys.argv[1] if len(sys.argv) > 1 else "02:45"
payload = {"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": time}
r = requests.post("http://127.0.0.1:8000/webhook", json=payload)
print(r.status_code, r.json())