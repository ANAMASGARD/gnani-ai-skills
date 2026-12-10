---
name: speech-to-text
description: >-
  Implement Gnani Prisma transcription of recorded clips, realtime PCM or batch jobs in Python or Node. Use for STT code, language detection, transcript formatting and speaker labels. For an immediate in-chat audio operation use the available runtime MCP tools.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Transcribe speech with Prisma

Choose the interface by the input. All speech requests go to `api.vachana.ai` with the Model API key in `X-API-Key-ID`. Keep it server-side. The `v3` in the path does **not** select Prisma v3.0.

| Input | Request | Model selection and output |
| --- | --- | --- |
| One clip up to 30 seconds | `POST /stt/v3`, multipart `audio_file` | Set form field `model=prisma-v3.0`. Omit it for v2.5. Read top-level `transcript`. |
| Microphone or live call | `wss://api.vachana.ai/stt/v3/stream` | Send `model`, `language_code` and `x-sample-rate` as upgrade headers. Audio frames are binary. |
| Long audio, several files or speaker labels | `POST /stt/v3/batch/jobs` | Set `config.model` explicitly. Completed files have separate transcript URLs. |

## Start with one clip

For a WAV, MP3, OGG, FLAC, AAC or M4A file with speech, try this from a backend shell. Let the multipart client generate the boundary.

```bash
curl --fail-with-body --max-time 45 https://api.vachana.ai/stt/v3 \
  -H "X-API-Key-ID: $GNANI_API_KEY" -F 'audio_file=@sample.wav' \
  -F model=prisma-v3.0 -F language_code=indic-auto
```

With `gnani-vachana` installed and the same environment key:

```python
from gnani.stt import GnaniSTTClient

result = GnaniSTTClient(timeout=45).transcribe(
    "sample.wav", language_code="hi-IN", model="prisma-v3.0"
)
print(result["transcript"])
```

Prisma v2.5 takes one explicit locale on REST. On v3.0 read `detected_language_code` when present. Test silence separately from failure. A successful result can have an empty transcript. Check `truncated` before treating a result as complete. See [Node multipart and model options](references/rest.md).

## Choose the output you need

- Use v3.0 for `indic-auto`, one to four candidate locales, `codemix`, or Latin-script `transliterate` on REST and realtime. Use `keyterms` for names and short phrases. Supply `topic`, `speaker_names` or `previous_text` only when there is useful context. Speaker name hints do not identify speakers.
- Use v2.5 for word boosting with `bias_list` and `bias_score`. For Hindi or English numbers request `format=transcribe`. The optional `output.literal` may carry the unformatted words. Use `itn_native_numerals` on REST/realtime for native-script digits.
- Both models support find-and-replace on REST/realtime. Batch has its own options. For timestamps use documented batch segments. Do not promise per-word timing.

Read [realtime sessions](references/realtime.md) for framing, finality, commits and settings changes. Read [batch jobs](references/batch.md) for a complete bounded workflow, partial failures and signed uploads. The [endpoint reference](https://docs.gnani.ai/api/STT/speech-to-text.md) and [naming map](https://docs.gnani.ai/resources/naming-map.md) distinguish SDK keywords from wire fields.
