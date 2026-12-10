---
name: gnani-mcp
description: >-
  Use the installed gnani-mcp runtime to transcribe or synthesize audio now, inspect voices or operate on a known batch job. Also configure Gnani MCP clients and distinguish live actions from documentation lookup and code generation.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Operate the Gnani MCP servers

**To find documentation**, connect to `https://docs.gnani.ai/mcp` over HTTP. Its search tool accepts a query. No Model API credential is needed. If unavailable, look up the relevant page in [llms.txt](https://docs.gnani.ai/llms.txt) or Context7 `/websites/gnani_ai`.

**To perform a speech action now**, start the local stdio server from the published `gnani-mcp` package. It reads local audio, can upload it, and can write synthesized audio to disk. The subprocess needs a Model API key for inference. **To write application code**, use the endpoint or SDK documentation without performing a paid MCP call.

## Discover before calling

Initialize the server and inspect `tools/list` in the connected client. Namespaces added by a harness may differ. Version 0.2.2 exposed the following eight names.

| Intent | Tool | Important inputs or output |
| --- | --- | --- |
| Transcribe a short clip | `gnani_stt_transcribe` | `language_code`, one of `audio_path`, `audio_url`, `audio_base64`. Select the model for automatic language detection. |
| Submit long audio and wait | `gnani_stt_batch_transcribe` | `audio_path` or public `audio_url`, `language_code`, optional diarization settings. Keep the job ID if waiting times out. |
| Find or inspect jobs | `gnani_stt_batch_list_jobs`, `gnani_stt_batch_status` | Use `limit` and `cursor` for a list, `job_id` for status. Prefer a known ID over account-wide lookup. |
| Read transcripts or cancel | `gnani_stt_batch_get_transcripts`, `gnani_stt_batch_cancel` | Both take `job_id`. Confirm the intended job before cancellation. |
| Choose a voice | `gnani_tts_list_voices` | Filter on `model`, optionally `language` or `gender`. This local catalog can work without a key. |
| Save synthesized audio | `gnani_tts_synthesize` | `text`, `voice`, model and output options. Inspect the returned file path. The output directory is controlled by `GNANI_MCP_BASE_PATH`. |

There was **no Evon chat or voice-cloning tool** in this inventory. For a consented cloning integration, the Model API supports embedding creation and synthesis. Never invent an MCP name for an API feature.

For a request like “transcribe this WAV now”, use only the specified file and match the language/model. An absolute path must be accessible **on the server's machine**. For “show me how to transcribe”, return code. If the runtime is unavailable, explain that no action ran and provide the verified API alternative. Do not use a live job or a clone as a connectivity check.

See [client setup](references/clients.md), the [runtime guide](https://docs.gnani.ai/mcp/introduction.md) and [documentation access](https://docs.gnani.ai/api/introduction/build-with-ai.md).
