---
name: voice-cloning
description: >-
  Build Vachana VC v1 speaker embedding and speech synthesis requests from a recording authorized for cloning. Use for reusable speaker embeddings over REST, SSE or WebSocket.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Use an authorized voice with Vachana VC

Confirm the speaker agreed to **voice cloning**. An STT sample or permission to transcribe a recording does not establish that consent. Use synthetic fixtures for request construction until an authorized reference is available. Treat the recording and reusable embedding as sensitive.

1. Choose a clear 5–30 second WAV or MP3 with one speaker. Avoid background music and overlapping speech.
2. Upload multipart field `audio_file` to `POST https://api.vachana.ai/api/v1/tts/voice-clone/embeddings` with server-side `X-API-Key-ID`.
3. Read **`data.voice_clone_embedding`**. Preserve the whole object, including `embedding`, `shape` and `dtype`. Reuse it in memory or in access-controlled storage. Do not print it, check it in or manufacture a saved voice ID.
4. Send `speaker_embedding`, text and audio configuration to the ordinary synthesis transport. The embedding selects `vachana-vc-v1`. Omit stock-voice `voice`, `language` and `speed`.

## REST example

This Python script requires `requests`, a consented file named `reference.wav` and `GNANI_API_KEY`. It never writes the embedding to disk.

```python
import os
from pathlib import Path
import requests

base = "https://api.vachana.ai/api/v1/tts"
headers = {"X-API-Key-ID": os.environ["GNANI_API_KEY"]}
with open("reference.wav", "rb") as source:
    r = requests.post(base + "/voice-clone/embeddings", headers=headers,
                      files={"audio_file": ("reference.wav", source, "audio/wav")}, timeout=45)
r.raise_for_status()
embedding = r.json()["data"]["voice_clone_embedding"]
r = requests.post(base + "/inference", headers=headers, timeout=45, json={
    "model": "vachana-vc-v1", "text": "Welcome to the demo.",
    "speaker_embedding": embedding, "audio_config": {"container": "wav", "sample_rate": 24000},
})
r.raise_for_status()
Path("cloned.wav").write_bytes(r.content)
```

The Python speech SDK can synthesize using an existing embedding. Version 0.12.0 has no embedding-creation client. The HTTP embedding request above fills that gap.

For progressive audio, send the same payload to [POST SSE](https://docs.gnani.ai/api/VC/vc-sse.md) or [the WebSocket](https://docs.gnani.ai/api/VC/vc-websocket.md). For each SSE `chunk`, base64-decode the `audio` field in the event data. For a WS `audio` message decode `data.audio`. Preserve order, stop at `complete`, and handle `error` or premature disconnect. Close the connection on interruption. Clone limits differ from Timbre, including supported sample rates and containers. See the [embedding schema](https://docs.gnani.ai/api/VC/voice-clone-embeddings.md), [synthesis](https://docs.gnani.ai/api/VC/vc-inference.md) and [limits](https://docs.gnani.ai/api/VC/limits.md).
