---
name: voice-agents
description: >-
  Build a self-hosted real-time Gnani voice pipeline using LiveKit Agents, Pipecat or direct Prisma STT, Evon chat and Timbre TTS. Use for turn detection, interruption and multilingual media handling.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Compose a realtime voice conversation

For a self-hosted conversation the application owns the media transport, turn state and cancellation. Choose LiveKit for room/participant workers, Pipecat for a frame-processing pipeline, or direct sockets when an existing application already manages media. For a managed phone number, hosted deployment and console-managed integrations, consider Gnani Agent Builder.

## Wire one turn

1. Feed microphone or decoded telephony audio into the agreed sample rate. For a direct Prisma socket use mono PCM16LE. Coordinate local VAD with server segmentation. A speech-start event can interrupt playback. Only a final transcript should add a new user turn.
2. Send the conversation to Evon at `https://api.vachana.ai/v1` using Chat Completions and `model="evon-v3.5"`. Use `stream=True`, `reasoning_effort="none"` and a short response budget for spoken replies. The speech plugins supply STT and TTS. The framework's OpenAI-compatible LLM component supplies chat.
3. Deliver visible content in speakable phrases to Timbre. Tailor both the stock voice and the language to the chosen model. Match decoded audio to the output transport. For v3 multilingual recognition start with known candidates or `indic-auto`.
4. Keep tool calls in application code. Validate names and arguments, correlate results by tool-call ID, then synthesize the model's final answer. Never speak reasoning, partial JSON or tool arguments.
5. On barge-in, cancel in-flight generation, stop the active synthesis, discard queued audio for that turn and record only the assistant speech actually delivered. On disconnect stop producers, drain/cancel playback and close clients.

## Framework examples

- [LiveKit worker](references/livekit.md) configures the speech plugins and an Evon LLM in an `AgentSession`. Credentials for a deployed LiveKit room are separate from `GNANI_API_KEY`.
- [Pipecat pipeline](references/pipecat.md) composes Gnani services, an LLM context and the application's input/output transport.
- For direct integration the speech key is a server-side `X-API-Key-ID` header on both sockets. Prisma emits utterances and Timbre emits base64 audio messages. Build one coherent conversation history and bound both socket lifetimes.

Measure timestamped milestones in the same turn: end of user speech, final transcript, first visible LLM token and first playable audio. Test interruption during both generation and playback and check that a cancelled turn cannot resume speaking. No fixed latency estimate is portable across transports.

For an existing Google ADK TypeScript app, [gnani-adk](https://www.npmjs.com/package/gnani-adk) is an optional community integration. Version 0.1.1 imported with its explicit `@google/adk@2.5.0` peer. A released Python Gnani ADK CascadeLive interface was not established in this review.

See the [voice-agent recipe](https://docs.gnani.ai/api/LLM/recipes/voice-agent.md), [LiveKit plugin](https://docs.gnani.ai/livekit/introduction.md) and [Pipecat plugin](https://docs.gnani.ai/pipecat/introduction.md).
