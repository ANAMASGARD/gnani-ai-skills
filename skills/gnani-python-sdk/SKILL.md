---
name: gnani-python-sdk
description: >-
  Install or migrate the official gnani-vachana Python package, choose its sync or async clients, inspect transport signatures and identify gaps between the SDK and the wire API.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Select a Python client

Install `gnani-vachana`, import from **`gnani`**. For chat install `python -m pip install 'gnani-vachana[llm]'`. Supply `GNANI_API_KEY` in the process environment or use the constructor's `api_key=`. The speech clients default to the unversioned host `https://api.vachana.ai`. Avoid appending an endpoint to a client base URL.

These are the public interfaces inspected in **0.12.0**. Check the installed package when an older environment behaves differently.

| Import from | Client | Call and return |
| --- | --- | --- |
| `gnani.stt` | `GnaniSTTClient` | `transcribe(path, language_code=..., model=...)` returns a dict with `transcript`. `transcribe_bytes(data, filename=...)` accepts bytes. |
| `gnani.stt` | `GnaniSTTStreamClient` | Async context manager. `stream_audio` accepts raw PCM, or combine `send_audio` with `events()`. |
| `gnani.stt` | `GnaniSTTBatchClient` / `AsyncGnaniSTTBatchClient` | `transcribe(files, timeout=..., progress=False)` handles the lifecycle. `create_job` starts automatically unless `start=False`. Use the async class for asyncio. |
| `gnani.tts` | `GnaniTTSClient` | `synthesize(text, voice=..., model=..., audio_config=...)` returns bytes. Optional `output_file`. |
| `gnani.tts` | `GnaniTTSStreamClient` | `synthesize_stream(...)` is a **synchronous** SSE iterator. |
| `gnani.tts` | `GnaniTTSRealtimeClient` | `synthesize(...)` is an **async iterator** over WebSocket audio. Use `async for`. |
| `gnani.llm` | `GnaniLLMClient` / `AsyncGnaniLLMClient` | OpenAI-style `client.chat.completions.create(...)`. Use a context manager or close the client. |

## Check what your installation actually accepts

```python
from importlib.metadata import version
from inspect import signature
from gnani.stt import GnaniSTTClient
from gnani.tts import GnaniTTSStreamClient

print(version("gnani-vachana"))
print(signature(GnaniSTTClient.transcribe))
print(signature(GnaniTTSStreamClient.synthesize_stream))
```

- REST STT takes SDK `keywords=` for v3 key terms and `language_candidates=` for multiple locales. Direct REST uses `keyterms` and `language_code`. Batch methods take `diarization=`, `denoise=`, `speakers=` and `bias_words=`. Do not forward wire JSON blindly as Python keyword arguments.
- The realtime STT wrapper has no public `commit()` or `update_settings()` in 0.12.0. Use the wire protocol when those controls matter. REST substitution/word boosting is another direct-HTTP use case.
- For TTS pass an `AudioConfig` instance. The client can consume an embedding but has no method to create one. Keep the two-step cloning contract intact.
- Pin the version tested by the application, including Python and the optional OpenAI dependency. Although the package metadata declares Python ≥3.9, 0.12.0 failed to import on Python 3.9.21 when `gnani.log` evaluated `str | None`. The same release imported on 3.10.16 and 3.12.16. Use a tested interpreter or direct HTTP on a 3.9-only application.

See [PyPI](https://pypi.org/project/gnani-vachana/), the [SDK overview](https://docs.gnani.ai/python-sdk/introduction.md), [speech recognition](https://docs.gnani.ai/python-sdk/speech-to-text.md), [batch](https://docs.gnani.ai/python-sdk/speech-to-text-batch.md), [speech synthesis](https://docs.gnani.ai/python-sdk/text-to-speech.md) and [LLM clients](https://docs.gnani.ai/python-sdk/llm.md).
