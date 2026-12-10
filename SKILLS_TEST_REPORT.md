# Verification report

Tested **11 December 2026**, in a clean-at-start Fedora 44 x86-64 checkout. This report distinguishes real service calls, local framework execution, and requests built against fixtures.

## Environment and provenance

| Component | Version or evidence |
| --- | --- |
| Python and JavaScript | Python 3.12.16 in temporary virtual environments, Node 26.14.0 for Skills CLI and Node 24.22.3 for the additional JS generation check |
| Discovery and format | Skills CLI 1.10.1, official `skills-ref` 0.1.0 from [upstream commit 83021e2](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref) |
| Speech, chat and MCP | `gnani-vachana` 0.12.0, `openai` 3.66.0, `websockets` 17.4, `gnani-mcp` 0.2.2 |
| Frameworks | LiveKit Agents and Gnani plugin 1.9.2, Pipecat 1.18.0 and Gnani plugin 0.6.1, React 19.3.1 and Next.js 16.5.1 in a disposable embed test |
| Reference architecture | Inspected seven [Sarvam](https://github.com/sarvamai/skills/tree/bb6d01a) entry points, including vibe-coding, the MCP references, README, contributing guide, license and test report. The CLI listed its catalog and installed the six relevant domain/MCP skills into a temporary Codex project. |

Gnani's [index](https://docs.gnani.ai/llms.txt), endpoint Markdown, capability matrix and changelogs were consulted. The [source record](docs/SOURCES.md) lists the owning pages and known conflicts. Context7 libraries used were `/websites/gnani_ai` and `/vercel-labs/skills`. No private conversation, embedding, credential or signed result URL is stored here.

## Structural checks and reproducibility

- `python scripts/validate.py --install --sources` validated all 14 skill directories with the official `skills_ref.validate` implementation. There were zero duplicate names, missing local destinations or unlinked reference files. All 10 skill reference files resolved. The skill files linked 96 distinct Gnani documentation URLs. SHA-256 comparisons matched all 106 files in the source snapshot, including the index and changelogs.
- CLI `skills add . --list` discovered each of the 14 once. For both a single STT install and the wildcard full pack, the validator moved the installation source offline, queried each agent's project listing and compared installed files byte for byte with the source skills. All seven CLI targets passed.
- `python -m unittest discover -s tests -p 'test_*.py' -v` passed eight tests covering the installed SDK, Node multipart and binary responses, tool-call history, interleaved argument fragments, synthetic embeddings and Platform request scope. Python, JavaScript, shell and JSON skill fences also passed syntax checks. The JSX placement example was separately compiled and rendered.
- `actionlint .github/workflows/validate.yml` passed with actionlint 1.7.12. The workflow commands also passed from a fresh local source copy with a clean Python environment and Node 24.22.3.
- A fresh install of `gnani-vachana[llm]==0.12.0` succeeded on Python 3.9.21, but `gnani.stt`, `gnani.tts` and `gnani.llm` all failed to import at a runtime annotation in `gnani.log`. The same imports passed on 3.10.16 and 3.12.16. The SDK skill records that discrepancy with the declared minimum.

## Installation and agent execution

The pack uses the shared project skill directory where supported and each client's own path where required. File checks verify installed skill bodies and references independently of agent login.

| Client | Skills CLI and copied references | Agent runtime |
| --- | --- | --- |
| Codex | Project install | 31 activation sessions and paired generation. The intended skill was read first on all 28 relevant prompts. No pack skill was opened for the three unrelated prompts. |
| GitHub Copilot | Project install | CLI 1.0.7 invoked `agent-builder-api` through its native skill tool and produced the correct language discovery request. |
| Claude Code | Project install | CLI 2.1.340 returned 401 for expired OAuth. |
| Cursor | Project install | Isolated CLI was signed out. A desktop help probe bootstrapped an optional CLI. The newly created launchers were removed and the downloaded CLI moved into the temporary workspace. |
| Windsurf, Gemini CLI, Cline | Project install | File discovery/installation checked. No inference session verified. |
| OpenCode | Separate installation smoke | CLI 2.5.0 backend rejected or lacked the selected models. No successful answer recorded. |

## Paired generated-code evaluations

Each Python task ran twice in a fresh, read-only Codex CLI 0.175.0 session with the same `gpt-6.2-sol` model, low reasoning effort, inputs and tool access. One temporary project had the installed pack. The control project had no Gnani skills. Live credentials and network access were excluded during grading. [Prompts and reproduction instructions](tests/evals/README.md) cover both arms. The hosted-console checklist was manually reviewed. The remaining cases had executable assertions, with manual review of the batch and widget explanations.

| Scenario group | Without pack | With pack |
| --- | ---: | ---: |
| Prisma v3.0 REST, v2.5 REST, realtime, batch | 0/4 | 4/4 |
| Timbre REST, SSE and WebSocket | 0/3 | 3/3 |
| Evon chat, visible content/usage stream, parallel tool calls, JSON schema | 2/4 | 4/4 |
| Vachana embedding and synthesis request | 0/1 | 1/1 |
| LiveKit and Pipecat constructor/resource contracts | 0/2 | 2/2 |
| Runtime MCP routing and fallback | 0/1 | 1/1 |
| Hosted configuration, Platform auth, conversation logs and widget | 1/4 | 4/4 |
| **Total** | **3/19** | **19/19** |

The two baseline Evon passes were the content/usage and streamed tool-call decoders. The baseline also passed the hosted console checklist. Other failures included incorrect routes, missing implementations and unsupported constructors. A separate Node native `Request` test scored 0/1 without the pack and 1/1 with it after decoding the actual multipart body. Two Hindi routing prompts also activated `indian-languages` after the primary skill. These results describe this small dataset and harness.

## Live service checks

Inference used the [public English STT sample](https://docs.gnani.ai/api/introduction/sample-audio.md) and short synthetic synthesis text. The smoke checked transcript words or decoded audio, protocol termination and per-file results. Two small batch jobs were started and completed. No automated request created a hosted agent or called a telephone number.

| Model | Observed result |
| --- | --- |
| Prisma v2.5 | REST returned the expected model and recognizable words. WebSocket received a final transcript after paced PCM and commit. Batch progressed through CREATED, STARTING and COMPLETED. Its signed result contained transcript text and segments. |
| Prisma v3.0 | REST returned the expected model and `en-IN` for `indic-auto`. WebSocket returned a matching final transcript. Batch progressed through CREATED, STARTING, QUEUED and COMPLETED. Downloaded the signed result without a Gnani header. |
| Timbre v2.5, Pranav | REST produced a mono 16-kHz WAV with 20,480 PCM bytes. SSE completed with 20,480 decoded PCM bytes. WS completed with 25,600. |
| Timbre v3.0, Shivani | REST produced a mono 16-kHz WAV with 30,720 PCM bytes. SSE completed with 33,280 decoded PCM bytes. WS completed with 30,720. |
| Evon v3.5 | Chat, streaming, forced tool call and JSON-schema requests were scope-denied with the configured speech credential. A separate Bearer-only call returned 403 `scope_not_allowed`. No successful live Evon result was established with this key. |
| Vachana VC v1 | Offline upload and synthesis contract passed with a synthetic embedding. No recording authorized for cloning was supplied. No live clone was attempted. |
| Runtime MCP | Stdio initialize and `tools/list` succeeded. Eight tools were present, listed in the [MCP skill](skills/gnani-mcp/SKILL.md). A keyless voice listing returned 34 v3 voices. A keyless transcription produced an explicit missing-key error. A separately authorized runtime transcription of the public sample returned the expected words and `en-IN`. |
| Documentation MCP | Initialized without a Model API key and successfully queried `search_gnani_ai_documentation`. |
| Hosted Platform | Parsed the embedded OpenAPI definitions for all 26 operations in the indexed Platform API pages. Confirmed the server URL, HTTP verb, path and `x-api-key` header. Representative requests also passed against fixtures. No separately authorized Platform credential was available. No actual customer logs, calls or recordings were accessed. |

During the first matrix run each independent Evon case returned 403. The reusable [opt-in smoke](tests/live/smoke.py) now stops checking a denied model and stops the whole run on 401. These results cover small multipart batch upload and signed **downloads**. Large presigned upload was not tested.

## Framework and browser checks

Installed skill snippets constructed the actual LiveKit STT, LLM, TTS, Silero VAD and session with a shutdown callback. The Pipecat example built the ordered processors, both aggregators and VAD. Mocked SSE reached the real framework clients. Pipecat also emitted an interruption frame on synthetic barge-in. No live room or microphone session was used.

Hosted examples produced the documented verbs, scoped headers, nested parameters and response reads under interception. The Next.js script placement pattern mounted one script after a Strict Mode rerender using a synthetic URL. A public, vendor-documented universal bootstrap was not found. No real deployed widget was rendered.

## Distribution

Before publication, a read-only `skills add ANAMASGARD/gnani-ai-skills --list` check with telemetry disabled returned `SKILLS_NO_VALID_SKILLS` for the original public revision `70d52e3`, which contained only internal drafts. The repository's [public skills.sh path](https://www.skills.sh/ANAMASGARD/gnani-ai-skills) returned HTTP 404 at that time.

On **11 December 2026**, all 14 skills were [pushed to the public default branch](https://github.com/ANAMASGARD/gnani-ai-skills/commit/dee5dc3f07c7ccd1f7f7f5b4b6d566aa561e318e). The [GitHub Actions validation job passed](https://github.com/ANAMASGARD/gnani-ai-skills/actions/runs/48643935985). The optional live job was skipped on push as configured.

- In a fresh project and an isolated home without GitHub credentials, ran `npx skills add ANAMASGARD/gnani-ai-skills` with Skills CLI 1.10.1. Selected all 14 skills at project scope. The lockfile recorded the public GitHub source and the published commit for each skill. All 24 installed skill and reference files matched the commit byte for byte, and the Codex project inventory listed all 14.
- Anonymous telemetry was enabled for that single public installation. The CLI's install event named the repository and all 14 skills, and the skills.sh endpoint returned HTTP 200.
- The [public directory listing](https://www.skills.sh/anamasgard/gnani-ai-skills) returned HTTP 200 and linked all 14 skill names. Each linked page returned HTTP 200 and displayed the heading from its published `SKILL.md`.
