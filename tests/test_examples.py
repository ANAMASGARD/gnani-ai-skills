"""Execute published snippets with synthetic inputs and intercepted transports."""
import contextlib
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import wave

import httpx2
import openai
import requests

from scripts.validate import FENCE, SKILLS


def blocks(path, language="python"):
    return [code for tag, code in FENCE.findall((SKILLS / path).read_text()) if tag == language]


def run_python(path, index=0):
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(blocks(path)[index], path, "exec"), ns)
    return ns


def wav():
    data = io.BytesIO()
    with wave.open(data, "wb") as writer:
        writer.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        writer.writeframes(b"\x01\x00" * (6 * 16000))
    return data.getvalue()


def response(data, status=200):
    r = requests.Response()
    r.status_code = status
    r._content = data if isinstance(data, bytes) else json.dumps(data).encode()
    r.headers["Content-Type"] = "audio/wav" if isinstance(data, bytes) else "application/json"
    return r


class DocumentedExamples(unittest.TestCase):
    def setUp(self):
        work = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(contextlib.chdir(work))
        self.enterContext(patch.dict(os.environ, {"GNANI_API_KEY": "speech-fixture",
            "GNANI_PLATFORM_API_KEY": "platform-fixture", "GNANI_TEST_BOT_ID": "bot/a"}))
        self.enterContext(patch.object(socket.socket, "connect", side_effect=AssertionError("unexpected network")))
        self.audio = wav()
        Path("sample.wav").write_bytes(self.audio)

    def test_speech_sdk_serializes_requests(self):
        def send(session, method, url, **kw):
            self.assertEqual(method.upper(), "POST")
            self.assertEqual(kw["headers"]["X-API-Key-ID"], "speech-fixture")
            self.assertGreater(kw["timeout"], 0)
            if url == "https://api.vachana.ai/stt/v3":
                upload = kw["files"]["audio_file"]
                self.assertEqual((upload[1] if isinstance(upload, tuple) else upload).read(), self.audio)
                self.assertEqual((kw["data"]["model"], kw["data"]["language_code"]), ("prisma-v3.0", "hi-IN"))
                return response({"transcript": "fixture"})
            self.assertEqual(url, "https://api.vachana.ai/api/v1/tts/inference")
            payload = kw["json"]
            self.assertEqual((payload["model"], payload["voice"], payload["language"]),
                             ("timbre-v3.0", "Shivani", "hi-IN"))
            self.assertEqual(payload["audio_config"]["container"], "wav")
            return response(self.audio)
        with patch.object(requests.Session, "request", send):
            run_python("speech-to-text/SKILL.md")
            run_python("text-to-speech/SKILL.md")
        self.assertEqual(Path("welcome.wav").read_bytes(), self.audio)

    def test_cloning_preserves_embedding_and_omits_stock_controls(self):
        Path("reference.wav").write_bytes(self.audio)
        embedding = {"shape": [1, 768], "dtype": "torch.bfloat16", "embedding": "synthetic"}
        with patch.object(requests.Session, "request", side_effect=[
            response({"data": {"voice_clone_embedding": embedding}}), response(self.audio)]) as send:
            run_python("voice-cloning/SKILL.md")
        first, second = send.call_args_list
        self.assertEqual(first.kwargs["url"], "https://api.vachana.ai/api/v1/tts/voice-clone/embeddings")
        self.assertEqual(first.kwargs["files"]["audio_file"][0], "reference.wav")
        self.assertEqual(second.kwargs["url"], "https://api.vachana.ai/api/v1/tts/inference")
        self.assertEqual(second.kwargs["json"]["speaker_embedding"], embedding)
        self.assertFalse({"voice", "speed", "language"} & second.kwargs["json"].keys())
        self.assertEqual(Path("cloned.wav").read_bytes(), self.audio)

    def test_evon_tool_round_trip(self):
        requests_seen = []
        def handle(req):
            self.assertEqual(str(req.url), "https://api.vachana.ai/v1/chat/completions")
            self.assertEqual(req.headers["authorization"], "Bearer speech-fixture")
            self.assertEqual(req.headers["x-api-key-id"], "speech-fixture")
            body = json.loads(req.content)
            self.assertEqual((body["model"], body["reasoning_effort"]), ("evon-v3.5", "none"))
            self.assertIs(body["stream"], False)
            requests_seen.append(body)
            first = len(requests_seen) == 1
            message = {"role": "assistant", "content": None if first else "Available."}
            if first:
                self.assertEqual(body["tools"][0]["function"]["name"], "stock")
                message["tool_calls"] = [{"type": "function", "id": "call-demo",
                    "function": {"name": "stock", "arguments": '{"sku":"A7"}'}}]
            else:
                msg = body["messages"][-1]
                self.assertEqual((msg["role"], msg["tool_call_id"]), ("tool", "call-demo"))
                self.assertEqual(json.loads(msg["content"]), {"available": True})
            # A forced function can arrive even with a stop finish.
            return httpx2.Response(200, json={"id": "demo", "object": "chat.completion", "created": 0,
                "model": body["model"], "choices": [{"index": 0, "message": message, "finish_reason": "stop"}]})
        client_class = openai.OpenAI
        def make_client(**kwargs):
            return client_class(**kwargs, http_client=httpx2.Client(transport=httpx2.MockTransport(handle)))
        with patch.object(openai, "OpenAI", make_client):
            run_python("chat/references/tools-and-json.md")
        self.assertEqual(len(requests_seen), 2)

    def test_fragmented_parallel_calls_and_truncation(self):
        from types import SimpleNamespace as Obj
        def chunk(items, finish=None):
            ds = [Obj(index=i, id=ident, function=Obj(name=n, arguments=args)) for i, ident, n, args in items]
            return Obj(choices=[Obj(delta=Obj(tool_calls=ds), finish_reason=finish)])
        assemble = run_python("chat/references/tools-and-json.md", 1)["assemble_calls"]
        pieces = [chunk([(1, "second", "stock", '{"sku":'), (0, "first", "stock", "{")]),
                  chunk([(0, None, None, '"sku":"A7"}'), (1, None, None, '"A7"}')])]
        with self.assertRaises(ValueError):
            assemble(pieces)
        out = assemble([*pieces, chunk([], "tool_calls"), Obj(choices=[])])
        self.assertEqual([c["id"] for c in out], ["first", "second"])
        self.assertTrue(all(json.loads(c["arguments"]) == {"sku": "A7"} for c in out))

    def test_platform_environment_pagination_and_scope(self):
        with patch.object(requests.Session, "request", return_value=response(
                {"response": {"data": [{"conversationId": "fixture"}]}})) as send:
            run_python("conversation-analytics/SKILL.md")
        kw = send.call_args.kwargs
        self.assertEqual((kw["method"].lower(), kw["url"]), ("post", "https://api.inya.ai/platform/v1/conversations/logs"))
        self.assertEqual(kw["params"], {"environment": "development", "botId": "bot/a"})
        self.assertEqual(kw["json"], {"pageNo": 1, "pageSize": 5})
        self.assertEqual(kw["headers"], {"x-api-key": "platform-fixture"})

    def run_node(self, path, inspect_request):
        # Shadow fetch before evaluating the actual ES module. Only the temp directory is used for output.
        prelude = '''import assert from "node:assert/strict";
let sent = 0;
globalThis.fetch = async (target, options) => {
  sent++;
  const request = new Request(target, options);
  assert.ok(options.signal instanceof AbortSignal);
''' + inspect_request + "\n};\n"
        js = prelude + blocks(path, "javascript")[0] + "\nassert.equal(sent, 1);"
        subprocess.run(["node", "--input-type=module", "-e", js], check=True, timeout=10,
                       stdout=subprocess.DEVNULL)

    def test_node_multipart_audio(self):
        self.run_node("speech-to-text/references/rest.md", '''
  assert.equal(request.url, "https://api.vachana.ai/stt/v3");
  assert.equal(request.method, "POST");
  assert.equal(request.headers.get("X-API-Key-ID"), "speech-fixture");
  const data = await request.formData();
  assert.deepEqual([data.get("model"), data.get("language_code"), data.get("format")],
                   ["prisma-v3.0", "hi-IN,en-IN", "codemix"]);
  const audio = data.get("audio_file");
  assert.equal(audio.name, "sample.wav");
  assert.equal(Buffer.from(await audio.arrayBuffer()).toString("ascii",0,4), "RIFF");
  return Response.json({transcript: "fixture", detected_language_code: "en-IN"});
''')

    def test_node_audio_is_binary(self):
        self.run_node("text-to-speech/SKILL.md", '''
  assert.equal(request.url, "https://api.vachana.ai/api/v1/tts/inference");
  assert.equal(request.method, "POST");
  assert.equal(request.headers.get("X-API-Key-ID"), "speech-fixture");
  const body = await request.json();
  assert.deepEqual([body.model, body.voice, body.audio_config.container], ["timbre-v2.5", "Pranav", "wav"]);
  return new Response(await (await import("node:fs/promises")).readFile("sample.wav"));
''')
        self.assertEqual(Path("welcome.wav").read_bytes(), self.audio)

    def test_widget_read_is_server_scoped(self):
        self.run_node("chat-widget/SKILL.md", '''
  assert.equal(request.url, "https://api.inya.ai/platform/v1/agents/bot%2Fa/chat-sdk-config?environment=development");
  assert.equal(request.method, "GET");
  assert.deepEqual([...request.headers], [["x-api-key", "platform-fixture"]]);
  return Response.json({response: {chatSdkConfig: {enabled: true, allowedOrigins: ["https://example.test"]}}});
''')
