---
name: gnani-api-debugging
description: >-
  Diagnose failing Gnani Model or Agent Builder Platform requests, authentication and scope errors, stream termination, malformed audio, stalled batch jobs or Python SDK mismatches.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Diagnose a Gnani request

First identify the failing operation and surface. Record the verb, host, path, status, redacted provider code, request ID and SDK version. Keep keys, signed query strings, voice embeddings and user audio/transcripts out of diagnostics.

| Surface | Expected address and credential | First check |
| --- | --- | --- |
| Prisma, Timbre, voice cloning | `api.vachana.ai`, `X-API-Key-ID` | Server-side header on HTTP or WebSocket upgrade. Check model and entitlement. |
| Evon Chat Completions | `https://api.vachana.ai/v1/chat/completions`, Model API key | Check the SDK's resolved base URL. Do not append `/v1` twice. The HTTP reference documents Bearer and `X-API-Key-ID`. |
| Agent Builder Platform | `https://api.inya.ai/platform/v1/...`, separate `x-api-key` | Check permission (`agents` or `conversations`), role and endpoint-specific environment. |
| Presigned upload or download | Exact URL issued for that file | No Gnani credential on the storage request. Check expiry, method and required upload headers. |

## Isolate the layer

- **401/403** — Inspect header **names**, whether the server process inherited its variable, and key scope. Fix credentials or role before retrying. A documentation MCP search succeeding says nothing about inference authorization.
- **400/422** — Check content type, required fields and where they belong. `audio_file` is multipart on STT REST, batch uses `files`, TTS uses JSON. Check model/voice pairing, format and text length. SDKs can reject an argument before any request. Compare `inspect.signature` and the endpoint schema.
- **429** — Inspect `Retry-After` and the provider code. Throttling, concurrent sessions and daily quotas have different recovery times. Add bounded backoff for safe reads. Do not repeat a possibly accepted synthesis, create or test call as a generic retry.
- **Connection opens, but no transcript** — Check PCM16LE mono, actual sample rate, real-time pacing and raw frames. Wait for the `connected` event. End the utterance with silence or a supported commit and read the final transcript. A WAV header or compressed telephony frames can produce silence or garbage.
- **Audio is noise or a truncated file** — Check the negotiated codec and container. Binary REST audio, SSE base64 and WS JSON require different decoding. Treat stream `error` or EOF before completion as failure. Close producers and discard incomplete output.
- **Batch appears stalled** — Query the known ID. `CREATED` needs a start on the raw API. Read progress, file errors and terminal state, including `PARTIAL_FAILURE`. Re-fetch file listings for expired result URLs. Use a deadline and resume by ID instead of creating another job.
- **5xx or ambiguous disconnect** — Compare against one small authorized example or an offline fixture. Check a known job before resubmission. Record a correlation ID for support if an endpoint consistently fails with valid input.

Match the error **shape** as well as the HTTP status. Speech gateway details, batch `error` and `message`, OpenAI-style Evon errors and Platform envelopes differ. Consult the [speech error reference](https://docs.gnani.ai/api/introduction/errors.md), [Evon errors](https://docs.gnani.ai/api/LLM/errors.md), [Platform errors](https://docs.gnani.ai/Platform/Error_Reference.md) and [current limits](https://docs.gnani.ai/resources/limits-and-billing.md).
