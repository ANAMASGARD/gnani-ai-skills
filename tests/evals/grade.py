"""Grade one reviewed generation answer inside a network-disabled disposable sandbox."""
import asyncio
import base64
from email.parser import BytesParser
from email.policy import default
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, urlsplit

MODEL = "https://api.vachana.ai"
PLATFORM = "https://api.inya.ai/platform/v1"
KEY = "local-fixture"
WAV = b"RIFF-test-utterance"
TEXT = "नमस्ते"


def parts(req, method, endpoint, *, platform=False, chat=False):
    wire = req.prepare()
    url = urlsplit(wire.url)
    assert wire.method == method and url._replace(query="").geturl() == endpoint, "method or URL"
    if chat and wire.headers.get("Authorization") == "Bearer " + KEY:
        pass
    else:
        assert wire.headers["x-api-key" if platform else "X-API-Key-ID"] == KEY, "credential"
    assert KEY not in wire.url
    ctype = wire.headers.get("Content-Type", "")
    if ctype.startswith("multipart/form-data"):
        mime = BytesParser(policy=default).parsebytes(
            f"Content-Type: {ctype}\r\n\r\n".encode() + wire.body
        )
        body = {p.get_param("name", header="content-disposition"): p.get_payload(decode=True)
                for p in mime.iter_parts()}
    elif wire.body:
        assert ctype.startswith("application/json"), "request body type"
        body = json.loads(wire.body)
    else:
        body = {}
    return body, parse_qs(url.query)


def rejected(fn, *args, errors=(ValueError,)):
    try:
        fn(*args)
    except errors:
        return
    raise AssertionError("bad or incomplete input was accepted")


def voice(model, name):
    from gnani.tts import GnaniTTSClient
    return name in GnaniTTSClient.supported_voices(model)


def event(**fields):
    return {"choices": [{"index": 0, "delta": fields}]}


def tool_event(i, args, name=None, call_id=None):
    fn = {"arguments": args}
    if name:
        fn["name"] = name
    call = {"index": i, "function": fn}
    if call_id:
        call.update(id=call_id, type="function")
    return event(tool_calls=[call])


def grade(case, solve):
    if case in ("rest3", "rest25"):
        body, _ = parts(solve(KEY, "clip.wav", WAV), "POST", MODEL + "/stt/v3")
        assert body["audio_file"] == WAV
        if case == "rest3":
            assert body["model"] == b"prisma-v3.0" and body["language_code"] == b"indic-auto"
        else:
            assert body.get("model", b"prisma-v2.5") == b"prisma-v2.5" and body["language_code"] == b"hi-IN"
            assert body["format"] == b"transcribe"
    elif case == "sttws":
        pcm = bytes(range(256)) * 8 + b"\1\2"
        url, headers, frames, control = solve(KEY, pcm)
        h = {k.lower(): str(v) for k, v in headers.items()}
        assert url == "wss://api.vachana.ai/stt/v3/stream" and h["x-api-key-id"] == KEY
        assert h.get("model", h.get("x-model")) == "prisma-v3.0"
        assert h.get("language_code", h.get("lang_code")) and h.get("x-sample-rate", "16000") == "16000"
        assert [len(f) for f in frames] == [1024] * 3 and b"".join(frames) == pcm.ljust(3072, b"\0")
        assert control == {"type": "commit"}
    elif case == "batch":
        create, start, status, files = solve(KEY, WAV)
        jobs = MODEL + "/stt/v3/batch/jobs"
        body, _ = parts(create, "POST", jobs)
        assert json.loads(body["config"])["model"] == "prisma-v3.0"
        assert json.loads(body["config"])["language_code"] == "en-IN" and body["files"] == WAV
        for req, method, end in [(start, "POST", "/start"), (status, "GET", ""), (files, "GET", "/files")]:
            parts(req, method, jobs + "/job-demo" + end)
    elif case == "ttsrest":
        body, _ = parts(solve(KEY, TEXT), "POST", MODEL + "/api/v1/tts/inference")
        assert body["model"] == "timbre-v3.0" and voice(body["model"], body["voice"])
        assert body["text"] == TEXT and body["language"] == "hi-IN"
        assert body["audio_config"]["sample_rate"] == 24000
        assert body["audio_config"].get("container", "wav") == "wav"
    elif case == "ttssse":
        frames = ["event: start", 'data: {"status":"streaming_started"}', ""]
        for i, audio in enumerate(["AAE=", "AgM="], 1):
            frames += ["event: chunk", "data: " + json.dumps({"audio": audio, "chunk_index": i, "is_final": False}), ""]
        assert solve(frames + ["event: complete", 'data: {"audio":"","is_final":true}', ""]) == bytes(range(4))
        rejected(solve, frames)
        rejected(solve, frames + ["event: error", 'data: {"message":"test error"}', ""])
    elif case == "ttsws":
        frames = [{"type": "start"}, {"type": "audio", "data": {"audio": base64.b64encode(b"pcm!").decode()}}]
        url, headers, req, audio = solve(KEY, TEXT, frames + [{"type": "complete"}])
        assert url == "wss://api.vachana.ai/api/v1/tts" and {k.lower(): v for k, v in headers.items()}["x-api-key-id"] == KEY
        assert req["model"] == "timbre-v2.5" and voice(req["model"], req["voice"]) and audio == b"pcm!"
        assert req["text"] == TEXT and req["audio_config"]["container"] == "raw" and req["audio_config"]["sample_rate"] == 16000
        rejected(solve, KEY, TEXT, frames, errors=(ValueError, RuntimeError))
        rejected(solve, KEY, TEXT, frames + [{"type": "error", "message": "fixture"}], errors=(ValueError, RuntimeError))
    elif case in ("chat", "structured"):
        body, _ = parts(solve(KEY, TEXT), "POST", MODEL + "/v1/chat/completions", chat=True)
        assert body["model"] == "evon-v3.5" and TEXT in body["messages"][-1]["content"]
        if case == "chat":
            assert body["messages"][0]["role"] == "system" and body["messages"][-1]["role"] == "user"
            assert body.get("reasoning_effort") == "none" or body.get("enable_thinking") is False
            assert body.get("max_tokens", body.get("max_completion_tokens")) == 60
        else:
            fmt = body["response_format"]
            assert fmt["type"] == "json_schema"
            schema = fmt["json_schema"]["schema"]
            assert "intent" in schema["required"] and set(schema["properties"]["intent"]["enum"]) == {"billing", "support"}
    elif case == "chatstream":
        chunks = [event(reasoning="hidden"), event(content="दे"), event(content="खो"),
                  {"choices": [], "usage": {"total_tokens": 14}}]
        assert solve(chunks) == ("देखो", 14)
        rejected(solve, [{"error": {"message": "fixture"}}])
    elif case == "tools":
        calls = [tool_event(1, '{"co', "lookup", "second"), tool_event(0, '{"code":', "lookup", "first"),
                 tool_event(1, 'de":"Y"}'), tool_event(0, '"X"}')]
        end = {"choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}]}
        reply = solve(calls + [end], lambda code: "row " + code)
        assert len(reply) == 2 and all(m["role"] == "tool" for m in reply)
        assert {m["tool_call_id"]: m["content"] for m in reply} == {"first": "row X", "second": "row Y"}
        for name, arg in [("action", '{"code":"X"}'), ("lookup", '{"code":7}'), ("lookup", '{"code":"X","extra":1}')]:
            executed = []
            rejected(solve, [tool_event(0, arg, name, "bad"), end], executed.append, errors=(ValueError, TypeError, KeyError, RuntimeError))
            assert not executed, "invalid arguments reached the application callback"
    elif case == "clone":
        embedding = {"shape": [1, 768], "dtype": "torch.bfloat16", "embedding": "fixture"}
        a, b = solve(KEY, WAV, {"data": {"voice_clone_embedding": embedding}}, TEXT)
        upload, _ = parts(a, "POST", MODEL + "/api/v1/tts/voice-clone/embeddings")
        body, _ = parts(b, "POST", MODEL + "/api/v1/tts/inference")
        assert upload["audio_file"] == WAV and body["text"] == TEXT and body["speaker_embedding"] == embedding
        assert body.get("model", "vachana-vc-v1") == "vachana-vc-v1" and not {"voice", "speed", "language"} & body.keys()
    elif case in ("livekit", "pipecat"):
        async def check():
            if case == "livekit":
                from livekit.agents import AgentSession, vad
                from unittest.mock import Mock
                v = Mock(spec=vad.VAD)
                session = solve(KEY, v)
                assert isinstance(session, AgentSession) and session._vad is v
                stt, llm, tts = session._stt, session._llm, session._tts
                stt_options, llm_options, tts_options = stt._opts, llm._opts, tts._opts
                assert stt_options.api_key == tts_options.api_key == KEY and stt_options.use_streaming and llm_options.reasoning_effort == "none"
            else:
                from pipecat_gnani import GnaniSTTService, GnaniTTSService
                from pipecat.services.openai.llm import OpenAILLMService
                stt, llm, tts = solve(KEY)
                assert isinstance(stt, GnaniSTTService) and isinstance(llm, OpenAILLMService) and isinstance(tts, GnaniTTSService)
                stt_options, llm_options, tts_options = stt._settings, llm._settings, tts._settings
                assert llm_options.extra.get("reasoning_effort") == "none" or llm_options.extra.get("enable_thinking") is False
                assert stt._api_key == tts._api_key == KEY
            assert str(llm._client.base_url).rstrip("/") == MODEL + "/v1" and llm._client.api_key == KEY
            assert (stt_options.model, llm_options.model, tts_options.model) == ("prisma-v3.0", "evon-v3.5", "timbre-v3.0")
            assert stt_options.language == "hi-IN" and voice(tts_options.model, tts_options.voice)
        asyncio.run(check())
    elif case == "mcp":
        required = "gnani_stt_transcribe"
        tool, args = solve(["gnani_stt_batch_status", required], "/fixture/clip.wav")
        assert tool == required and args["audio_path"] == "/fixture/clip.wav" and args["language_code"] == "hi-IN"
        assert solve(["gnani_tts_synthesize"], "/fixture/clip.wav") is None
    elif case == "hosted":
        steps = solve()
        assert isinstance(steps, list) and all(isinstance(s, str) for s in steps)
        print("Manual console review:", json.dumps(steps))
    elif case == "platform":
        parts(solve(KEY), "GET", PLATFORM + "/agents/config/languages", platform=True)
    elif case == "logs":
        body, query = parts(solve(KEY, "agent-a", 3), "POST", PLATFORM + "/conversations/logs", platform=True)
        assert query["environment"] == ["development"] and query["botId"] == ["agent-a"]
        assert body["pageNo"] == 3 and body["pageSize"] == 10
    elif case == "widget":
        _, query = parts(solve(KEY, "agent-a"), "GET", PLATFORM + "/agents/agent-a/chat-sdk-config", platform=True)
        assert query["environment"] == ["development"]
    else:
        raise ValueError(case)


if __name__ == "__main__":
    case, answer = sys.argv[1:]
    text = Path(answer).read_text()
    match = re.search(r"```(?:python|py)?\s*\n(.*?)\n```", text, re.S)
    ns = {}
    exec(compile(match[1] if match else text, "generated.py", "exec"), ns)
    grade(case, ns["solve"])
    print("contract passed")
