from fastapi.testclient import TestClient
from server import app, Scan
import os
import server

# tests use an independent database so original (scan.db) is never touched, deleted every run
server.DB = "test_scans.db"
if os.path.exists(server.DB):
    os.remove(server.DB)

client = TestClient(app)

def test_bad_time_rejected():
    r = client.post("/webhook", json={"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": "99:99"})
    assert r.status_code == 422

def test_bad_frame_rejected():
    r = client.post("/webhook", json={"file": "ep1.mkv", "frame": "frame251.jpg", "time": "02:45"})
    assert r.status_code == 422

def test_missing_field_rejected():
    r = client.post("/webhook", json={"file": "ep1.mkv", "time": "02:45"})
    assert r.status_code == 422

def test_empty_rejected():
    r = client.post("/webhook", json={"file": "", "frame": "frame_0251.jpg", "time": "02:45"})
    assert r.status_code == 422

def test_whitespace_rejected():
    r = client.post("/webhook", json={"file": "   ", "frame": "frame_0251.jpg", "time": "02:45"})
    assert r.status_code == 422

def test_lowercased():
    scan = Scan(file="EP1.MKV", frame="frame_0251.jpg", time="02:45")
    assert scan.file == "ep1.mkv"

def test_duplicate_detected():
    payload = {"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": "02:45"}
    first = client.post("/webhook", json=payload)
    second = client.post("/webhook", json=payload)
    assert first.json()["status"] == "saved"
    assert second.json()["status"] == "duplicate"