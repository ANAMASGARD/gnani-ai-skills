# Stream one utterance

The wire format is signed little-endian 16-bit mono PCM. For a 16 kHz input a 1,024-byte frame is 32 ms. Other documented rates are 8, 44.1 and 48 kHz. Decode telephony µ-law first. For a file, prepare it with `ffmpeg -i sample.wav -ac 1 -ar 16000 -f s16le sample.pcm`.

This Python example uses the synchronous client in `websockets`, a short file containing **one uninterrupted utterance**, and a bounded drain. Production duplex audio needs a receiver running while the sender is active.

```python
import json
import os
import time
from websockets.sync.client import connect

headers = {"X-API-Key-ID": os.environ["GNANI_API_KEY"], "model": "prisma-v3.0",
           "language_code": "indic-auto", "x-sample-rate": "16000"}
with connect("wss://api.vachana.ai/stt/v3/stream", additional_headers=headers,
             open_timeout=10, close_timeout=3) as ws:
    if json.loads(ws.recv(timeout=10))["type"] != "connected":
        raise RuntimeError("STT session was not ready")
    with open("sample.pcm", "rb") as audio:
        while frame := audio.read(1024):
            ws.send(frame.ljust(1024, b"\0"))
            time.sleep(0.032)
    ws.send(json.dumps({"type": "commit"}))
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline:
        msg = json.loads(ws.recv(timeout=max(0.01, deadline - time.monotonic())))
        if msg["type"] == "error":
            raise RuntimeError("Prisma stream failed")
        if msg["type"] == "transcript" and msg.get("is_final", True):
            print(msg["text"])
            break
    else:
        raise TimeoutError("No final utterance")
```

The endpoint documents `speech_start`, `processing`, then a `transcript` for a completed segment. `is_final` is documented true for these transcripts. Some examples omit it. Do not invent a partial-word stream. If another integration supplies interim captions, replace the draft and commit only the final event. Deduplicate final segments by `segment_id`. Detected language may be absent for empty or transliterated text.

The current upgrade headers are `language_code`, `model`, `format`, `keyterms`. Older `lang_code`, `x-model`, `x-format`, `x-keyterms` remain documented aliases. Sample rate still uses `x-sample-rate`. Server VAD controls speech boundaries. Tune the documented `x-vad-threshold` and silence settings to the actual source.

Use a JSON text frame `{"type":"commit"}` to finish an open utterance. Switch languages between utterances with `{"type":"update_settings","language_code":"ta-IN"}` and wait for `settings_updated`. Changing models, topic or previous context requires a new connection. Treat the 15-minute session limit and configured idle timeout separately. Reconnect at turn boundaries and carry only completed state.

The SDK's realtime audio helper lacks explicit commit/settings controls in 0.12.0. For that helper leave trailing silence so VAD can finish. See [wire events, settings and VAD](https://docs.gnani.ai/api/STT/stt-websocket.md) and [limits](https://docs.gnani.ai/api/STT/limits.md).
