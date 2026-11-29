import sys
import json
import requests
from collections import Counter

results = Counter() # counts server replies

# loads passed json file
with open (sys.argv[1]) as f:
    flags = json.load(f)

for entry in flags: # loops over and sends each entry to webhook
    file = sys.argv[2] # entries don't include the filename, so it's passed as an arg
    frame = entry["frame"]
    time = entry["time"]
    payload = {"file": file, "frame": frame, "time": time}
    r = requests.post("http://127.0.0.1:8000/webhook", json=payload)
    results[r.json()["status"]] += 1

print(dict(results)) # prints just the end count as a summary