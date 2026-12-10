---
name: text-to-speech
description: >-
  Implement Gnani Timbre text-to-speech with stock voices over REST, SSE or WebSocket. Use for speech generation code, expressive tags, voice/model selection and playable WAV or raw audio.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Synthesize speech with Timbre

Authenticate on the server with `X-API-Key-ID` at `api.vachana.ai`. Choose the model **and** one of its voices. Use catalog capitalization for wire requests. The REST schema specifies case-sensitive names. Some clients normalize their own inputs.

| Model | Example voice | Language and speed |
| --- | --- | --- |
| `timbre-v3.0` | `Shivani`, `Avinash` | Locale or `auto`. Use supported speeds 0.8, 1.0 or 1.2. Supports inline tags such as `<laugh>` and `<whispers>`. |
| `timbre-v2.5` | `Pranav`, `Nalini` | Locale, `auto`, or `hi-en` for Hinglish. Numeric speed 0.85–1.15. The wire API also documents `slow`, `medium` and `fast`. Use numeric speed with the Python SDK. Omit expressive tags. |

Limit each request to 2,048 characters. Split long passages at sentence boundaries. All voices can speak the ten listed languages. The [voice catalog](https://docs.gnani.ai/api/TTS/available-voices.md) gives v2.5 voices a recommended language. A model change requires a voice change.

## Generate one playable file

With `gnani-vachana` and `GNANI_API_KEY` set:

```python
from gnani.tts import AudioConfig, GnaniTTSClient

GnaniTTSClient(timeout=45).synthesize(
    "नमस्ते।", model="timbre-v3.0", voice="Shivani", language="hi-IN",
    audio_config=AudioConfig(container="wav", sample_rate=24000),
    output_file="welcome.wav",
)
```

In Node.js, use a server-side ES module:

```javascript
import { writeFile } from "node:fs/promises";
const r = await fetch("https://api.vachana.ai/api/v1/tts/inference", {
  method: "POST", signal: AbortSignal.timeout(45000),
  headers: { "Content-Type": "application/json", "X-API-Key-ID": process.env.GNANI_API_KEY },
  body: JSON.stringify({ text: "Welcome.", model: "timbre-v2.5", voice: "Pranav",
    language: "en-IN", audio_config: { container: "wav", sample_rate: 24000 } }),
});
if (!r.ok) throw new Error("Timbre HTTP " + r.status);
await writeFile("welcome.wav", Buffer.from(await r.arrayBuffer()));
```

## Select the playback protocol

| Interface | Route | What arrives |
| --- | --- | --- |
| REST | `POST /api/v1/tts/inference` | Audio bytes in the response body |
| SSE | `POST /api/v1/tts/sse` | Named events. Decode JSON `audio` from base64 in each `chunk`. Finish at `complete`. |
| WebSocket | `wss://api.vachana.ai/api/v1/tts` | Send a synthesis JSON message. Decode `data.audio` from `type: "audio"` messages. Wait for `complete` before reusing the connection. |

For live playback request raw PCM, match the consumer's sample rate and apply backpressure. For a file, use one valid header. Joining independently generated WAV files byte for byte creates an invalid recording. See [streaming audio and cancellation](references/streaming.md), [formats](https://docs.gnani.ai/api/TTS/audio-formats.md) and [limits](https://docs.gnani.ai/api/TTS/limits.md).
