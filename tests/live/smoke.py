"""Manual, billable Gnani checks. See CONTRIBUTING.md. No hosted resources or cloning."""

import argparse
import base64
import io
import json
import os
import re
import struct
import subprocess
import time
import wave

import requests
from websockets.sync.client import connect

API = "https://api.vachana.ai"
WS = "wss://api.vachana.ai"
SAMPLE = "https://docs.gnani.ai/audio/samples/en-IN.wav"


class ProviderError(Exception):
    def __init__(self, response):
        self.status = response.status_code
        # Keep response text and signed URLs out of CI logs.
        super().__init__(f"provider HTTP {self.status}")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def speech_matches(text):
    words = set(re.findall(r"[a-z]+", text.lower()))
    return len(words & {"hello", "help", "today", "please", "tell", "question"}) >= 3


def require_audio(data):
    check(len(data) >= 3200 and len(data) % 2 == 0 and data[:4] != b"RIFF", "invalid PCM framing")
    samples = struct.iter_unpack("<h", data)
    check(any(abs(s[0]) > 32 for s in samples), "silent PCM")
    return f"{len(data)} bytes of PCM"


def request(method, path, **kwargs):
    # Keep the key on this host. Signed downloads and the public sample use plain GET.
    time.sleep(1.1)
    r = requests.request(method, API + path, headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"]},
                         timeout=(10, 45), allow_redirects=False, **kwargs)
    if not 200 <= r.status_code < 300:
        with r:
            raise ProviderError(r)
    return r


def sse_lines(response):
    check("text/event-stream" in response.headers.get("Content-Type", ""), "expected SSE")
    deadline = time.monotonic() + 45
    for line in response.iter_lines():
        check(time.monotonic() < deadline, "SSE deadline exceeded")
        yield line


def prisma(model, transport, wav):
    v3 = model == "prisma-v3.0"
    fields = {"language_code": "indic-auto" if v3 else "en-IN"}
    if transport == "rest":
        if v3:
            fields["model"] = model
        r = request("POST", "/stt/v3", files={"audio_file": ("en-IN.wav", wav, "audio/wav")}, data=fields)
        body = r.json()
        check(body.get("model") == model and speech_matches(body["transcript"]), "incorrect model or transcript")
        if v3:
            check(body.get("detected_language_code") == "en-IN", "incorrect detected language")
        return "model and sample transcript matched"

    if transport == "ws":
        pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-ac", "1", "-ar",
                              "16000", "-f", "s16le", "pipe:1"], input=wav, capture_output=True,
                             timeout=15, check=True).stdout
        headers = {"X-API-Key-ID": os.environ["GNANI_API_KEY"], "x-sample-rate": "16000", "model": model, **fields}
        with connect(WS + "/stt/v3/stream", additional_headers=headers, open_timeout=10, close_timeout=3) as ws:
            check(json.loads(ws.recv(timeout=12))["type"] == "connected", "no connected event")
            for start in range(0, len(pcm), 1024):
                ws.send(pcm[start:start + 1024].ljust(1024, b"\0"))
                time.sleep(0.032)
            ws.send(json.dumps({"type": "commit"}))
            finals = []
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                event = json.loads(ws.recv(timeout=max(0.1, deadline - time.monotonic())))
                check(event["type"] != "error", "STT WebSocket error event")
                if event["type"] == "transcript" and event.get("is_final"):
                    finals.append(event["text"])
                    if speech_matches(" ".join(finals)):
                        return f"connected, commit sent, sample matched in {len(finals)} final event(s)"
        raise ValueError("no matching final transcript")

    jobs = "/stt/v3/batch/jobs"
    fields["model"] = model
    job = request("POST", jobs, files={"config": (None, json.dumps(fields), "application/json"),
                                      "files": ("en-IN.wav", wav, "audio/wav")}).json()
    check(job["status"] == "CREATED", "job wasn't created")
    path = f"{jobs}/{job['job_id']}"
    states = [job["status"], request("POST", path + "/start").json()["status"]]
    for _ in range(18):
        time.sleep(10)
        state = request("GET", path).json()["status"]
        if state != states[-1]:
            states.append(state)
        if state in {"COMPLETED", "FAILED", "PARTIAL_FAILURE", "START_FAILED", "CANCELLED"}:
            break
    check(states[-1] == "COMPLETED", "batch ended or timed out at " + states[-1])
    files = request("GET", path + "/files", params={"status": "COMPLETED", "limit": 1}).json()["data"]
    check(len(files) == 1, "missing completed file")
    url = files[0]["transcript_url"]
    check(url.startswith("https://"), "expected HTTPS result URL")
    with requests.get(url, timeout=20) as r:
        check(r.ok, "signed result unavailable")
        body = r.json()
    check(speech_matches(body["full_transcript"]) and body["segments"], "invalid batch transcript")
    return " → ".join(states) + ", sample and segments matched"


def timbre(model, transport):
    voice = "Shivani" if model == "timbre-v3.0" else "Pranav"
    body = {"model": model, "voice": voice, "text": "Hello there.", "language": "en-IN",
            "audio_config": {"container": "wav" if transport == "rest" else "raw", "sample_rate": 16000}}
    if transport == "rest":
        r = request("POST", "/api/v1/tts/inference", json=body)
        with wave.open(io.BytesIO(r.content)) as w:
            check((w.getframerate(), w.getsampwidth(), w.getnchannels()) == (16000, 2, 1), "wrong WAV format")
            return "WAV, " + require_audio(w.readframes(w.getnframes()))
    audio = bytearray()
    if transport == "sse":
        with request("POST", "/api/v1/tts/sse", json=body, stream=True) as r:
            event = ""
            for raw in sse_lines(r):
                if raw.startswith(b"event:"):
                    event = raw[6:].strip().decode()
                elif raw.startswith(b"data:"):
                    payload = json.loads(raw[5:])
                    check(event != "error", "TTS SSE error event")
                    if payload.get("audio"):
                        audio.extend(base64.b64decode(payload["audio"], validate=True))
                    if event == "complete" and payload.get("is_final"):
                        return "complete, " + require_audio(audio)
    else:
        with connect(WS + "/api/v1/tts", additional_headers={"X-API-Key-ID": os.environ["GNANI_API_KEY"]},
                     open_timeout=10, close_timeout=3) as ws:
            ws.send(json.dumps(body))
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                msg = json.loads(ws.recv(timeout=max(0.1, deadline - time.monotonic())))
                check(msg["type"] != "error", "TTS WebSocket error event")
                if msg["type"] == "audio":
                    audio.extend(base64.b64decode(msg["data"]["audio"], validate=True))
                elif msg["type"] == "complete":
                    return "complete, " + require_audio(audio)
    raise ValueError("stream ended without completion")


def evon(mode):
    path = "/v1/chat/completions"
    user = {"role": "user", "content": "Reply with only the word blue."}
    body = {"model": "evon-v3.5", "reasoning_effort": "none", "temperature": 0, "max_tokens": 96,
            "messages": [user], "stream": False}
    if mode == "stream":
        with request("POST", path, json={**body, "stream": True}, stream=True) as r:
            content = []
            for line in sse_lines(r):
                if line.startswith(b"data:"):
                    data = line[5:].strip()
                    if data == b"[DONE]":
                        check("blue" in "".join(content).lower(), "missing requested response")
                        return "requested content and [DONE]"
                    for choice in json.loads(data)["choices"]:
                        content.append(choice["delta"].get("content") or "")
        raise ValueError("stream ended without [DONE]")
    if mode == "schema":
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "answer", "schema": {
            "type": "object", "properties": {"color": {"type": "string", "enum": ["blue"]}},
            "required": ["color"], "additionalProperties": False}}}
        user["content"] = "Return JSON with color blue."
    if mode == "tools":
        user["content"] = "Look up the color for item 7 using the lookup tool. Reply with only its color."
        schema = {"type": "object", "properties": {"item": {"type": "integer"}}, "required": ["item"]}
        body.update(tools=[{"type": "function", "function": {"name": "lookup", "parameters": schema}}],
                    tool_choice="required")
        msg = request("POST", path, json=body).json()["choices"][0]["message"]
        calls = msg["tool_calls"]
        check(len(calls) == 1 and calls[0]["function"]["name"] == "lookup" and
              json.loads(calls[0]["function"]["arguments"]) == {"item": 7}, "unexpected tool call")
        body["messages"].extend([{"role": "assistant", "content": msg.get("content"), "tool_calls": calls},
                                 {"role": "tool", "tool_call_id": calls[0]["id"], "content": '{"color":"blue"}'}])
        body["tool_choice"] = "none"
    out = request("POST", path, json=body).json()["choices"][0]
    check(out["finish_reason"] == "stop", "incomplete response")
    content = out["message"]["content"]
    if mode == "schema":
        check(json.loads(content) == {"color": "blue"}, "JSON schema/value mismatch")
    else:
        check("blue" in content.lower(), "unexpected response content")
    return {"tools": "validated tool name/arguments, linked result and final answer",
            "schema": "typed JSON value matched", "chat": "requested answer and stop"}[mode]


def main():
    names = ([f"prisma-v{v}/{t}" for v in ("2.5", "3.0") for t in ("rest", "ws", "batch")] +
             [f"timbre-v{v}/{t}" for v in ("2.5", "3.0") for t in ("rest", "sse", "ws")] +
             [f"evon-v3.5/{t}" for t in ("chat", "stream", "tools", "schema")])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True, help="authorize the selected paid checks")
    parser.add_argument("--case", choices=names, action="append", help="repeatable; default runs all 16 cases")
    args = parser.parse_args()
    if not os.environ.get("GNANI_API_KEY"):
        parser.error("set GNANI_API_KEY in the environment")
    cases = args.case or names
    wav = None
    if any(case.startswith("prisma") for case in cases):
        with requests.get(SAMPLE, timeout=20) as sample:
            sample.raise_for_status()
            wav = sample.content
        with wave.open(io.BytesIO(wav)) as w:
            check(0 < w.getnframes() / w.getframerate() <= 30, "invalid public fixture")
    failed = 0
    denied_models = set()
    for name in cases:
        model, mode = name.split("/")
        if model in denied_models:
            print("SKIP", name, "credential denied for this model", flush=True)
            continue
        time.sleep(1.1)
        try:
            if model.startswith("prisma"):
                result = prisma(model, mode, wav)
            elif model.startswith("timbre"):
                result = timbre(model, mode)
            else:
                result = evon(mode)
            print("PASS", name, result, flush=True)
        except ProviderError as e:
            print("FAIL", name, str(e), flush=True)
            failed += 1
            if e.status == 401:
                break
            if e.status == 403:
                denied_models.add(model)
        except Exception as e:
            # Network exceptions may contain the signed URL. Only print controlled checks.
            detail = str(e) if type(e) is ValueError else type(e).__name__
            print("FAIL", name, detail, flush=True)
            failed += 1
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
