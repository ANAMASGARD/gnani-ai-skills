# Consume synthesis events

For SSE, use a server-side POST with the synthesis JSON body, `X-API-Key-ID` and `Accept: text/event-stream`. Browser EventSource cannot supply the required POST body. Parse **events**, not arbitrary network chunks. A `start` is metadata, `chunk` contains base64 audio, `complete` ends the request and `error` is terminal.

This bounded example uses the SDK's synchronous SSE iterator and writes **raw** 24 kHz PCM for a player. Closure releases the generator if playback stops early.

```python
from contextlib import closing
from gnani.tts import AudioConfig, GnaniTTSStreamClient

client = GnaniTTSStreamClient(timeout=30)
chunks = client.synthesize_stream("Your booking is ready.", model="timbre-v3.0",
    voice="Avinash", language="en-IN", audio_config=AudioConfig(container="raw", sample_rate=24000))
with closing(chunks), open("notice.pcm", "wb") as out:
    for chunk in chunks:
        out.write(chunk)
```

For a strict check of protocol completion, inspect the wire event. Some iterators can end at EOF without exposing the terminal marker. An empty body or an HTTP 200 alone cannot establish successful synthesis.

## Consume the WebSocket directly

Python 3.11+ and `websockets`. One text JSON request per utterance, one base64 field per audio message. The example collects one short utterance, then wraps the PCM **once** as a WAV.

```python
import asyncio
import base64
import json
import os
import wave
from websockets.asyncio.client import connect

async def render():
    audio = bytearray()
    async with asyncio.timeout(30), connect("wss://api.vachana.ai/api/v1/tts",
            additional_headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"]}) as ws:
        await ws.send(json.dumps({"text": "Welcome.", "voice": "Pranav", "model": "timbre-v2.5",
            "language": "en-IN", "audio_config": {"container": "raw", "sample_rate": 24000}}))
        while True:
            msg = json.loads(await ws.recv())
            if msg["type"] == "audio":
                audio.extend(base64.b64decode(msg["data"]["audio"], validate=True))
            elif msg["type"] == "error":
                raise RuntimeError("Synthesis failed")
            elif msg["type"] == "complete":
                break
    if not audio or len(audio) % 2:
        raise ValueError("Expected nonempty 16-bit PCM")
    with wave.open("notice.wav", "wb") as out:
        out.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        out.writeframes(audio)

asyncio.run(render())
```

For uninterrupted playback consume raw chunks incrementally. The allowed rates are 8, 16, 22.05, 24, 44.1 and 48 kHz. µ-law and A-law force 8 kHz. On interruption close the stream/socket and clear pending audio. Do not send an undocumented cancel message or reuse a socket with unread chunks from the interrupted request.

See [SSE event examples](https://docs.gnani.ai/api/TTS/tts-sse.md), [WebSocket messages](https://docs.gnani.ai/api/TTS/tts-websocket.md) and [SDK transports](https://docs.gnani.ai/python-sdk/text-to-speech.md).
