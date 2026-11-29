# webhook-validator

A webhook receiver that checks every payload, stores valid ones to SQLite, logs the bad ones with reason, and doesn't save the same record twice.


https://github.com/user-attachments/assets/24b96ced-058f-418b-9b27-5e52e4737299


## What happens to bad data

Send it an impossible timestamp:

```json
{"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": "99:99"}
```

The sender gets `{"status": "rejected"}`, nothing is saved, and `rejected.log` records exactly what was sent and the reason it failed:

```
{"body": {"file": "ep1.mkv", "frame": "frame_0251.jpg", "time": "99:99"}, "errors": [{"type": "value_error", "loc": ["body", "time"], "msg": "Value error, time must look like MM:SS", "input": "99:99", "ctx": {"error": "time must look like MM:SS"}}]}
```

Send a valid payload twice and the second reply is `"duplicate"`. The database only holds one copy.

It also rejects empty field values and requires frame names like `frame_0251.jpg`, and converts upper-case values into lower-case (so `EP1.MKV` and `ep1.mkv` are treated as the same file).

## Where the data comes from

The data comes from [AnimeGuard](https://github.com/logic-rules/AnimeGuard), a tool I built that scans anime episode files, flags scenes, and saves each flagged frame along with its timestamp (`frame_0251.jpg`, `02:45`). This webhook receives the flagged frames, along with the name of the episode file (`ep1.mkv`): it checks each one and stores it once.

To send a real AnimeGuard run through the webhook:

```
python send_flags.py path\to\flagged.json ep1.mkv
```

Running it twice shows the dedupe: the first run reports `saved`, the second reports `duplicate`.

## Run it

```
pip install -r requirements.txt
uvicorn server:app --reload
```

## The chaos test

Sends 100 mixed payloads: valid, 5 different bad kinds, and duplicates.

With the server running in a second terminal:

```
python chaos.py
```

Each run uses a fresh random file name, so you can run it as many times as you like.

Expected output:

```
got:      {'saved': 60, 'duplicate': 10, 'rejected': 30}
expected: {'saved': 60, 'duplicate': 10, 'rejected': 30}
PASS
```

## Tests

```
pytest -v
```
