import requests

payload = {"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": "02:45"}
r = requests.post("http://127.0.0.1:8000/webhook", json=payload)
print(r.status_code, r.json())