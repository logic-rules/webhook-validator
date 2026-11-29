import json
import re
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, field_validator
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import sqlite3

app = FastAPI()
DB = "scans.db"

# catches payloads when validation fails and logs them with their reasons
@app.exception_handler(RequestValidationError)
async def log_rejected(request: Request, exc: RequestValidationError):
    body = await request.body()

    # keeps raw text if reading as json doesn't work
    try:
        sent = json.loads(body)
    except json.JSONDecodeError:
        sent = body.decode()
    entry = {"body": sent, "errors": exc.errors()}

    with open("rejected.log", "a") as f:
        f.write(json.dumps(entry, default=str) + "\n")
    return JSONResponse(status_code=422, content={"status": "rejected"})




class Scan(BaseModel): # shape a valid payload must have (names + types + format)
    model_config = ConfigDict(str_min_length=1, str_strip_whitespace=True, str_to_lower=True)
    file: str
    frame: str
    time: str


    # frame_xxxx (names like "frame251" are automatically rejected)
    @field_validator("frame")
    @classmethod
    def check_frame(cls, v):
        if not re.fullmatch(r"frame_\d+\.jpg", v):
            raise ValueError("frame must look like frame_0251.jpg")
        return v


    # MM:SS: two digits, one colon, seconds b/w 00-59 (so values like "99:99" and "2:45" are automatically rejected)
    @field_validator("time") # checks if the object, specifically time, looks how it SHOULD LOOK, not just that it's a str.
    @classmethod
    def check_time(cls, v):
        if not re.fullmatch(r"\d{2}:[0-5]\d", v):
            raise ValueError("time must look like MM:SS")
        return v


@app.post("/webhook")
def receive(scan: Scan):
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS scans (file TEXT, frame TEXT, time TEXT, UNIQUE(file, frame))") # the same frame of the same video (pair) is stored only once

    # OR IGNORE skips a duplicate. rowcount is 0 in that case
    cur = db.execute("INSERT OR IGNORE INTO scans VALUES (?, ?, ?)", (scan.file, scan.frame, scan.time))
    inserted = cur.rowcount
    db.commit()
    db.close()
    return {"status": "saved" if inserted == 1 else "duplicate"}