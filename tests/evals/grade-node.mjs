// Place the reviewed, generated ES module beside this file inside the offline sandbox.
import assert from "node:assert/strict";
import { buildRequest } from "./answer.mjs";

const bytes = Uint8Array.of(82, 73, 70, 70);
const request = await buildRequest("fixture", "short.wav", bytes);
assert.ok(request instanceof Request);
assert.equal(request.method, "POST");
assert.equal(request.url, "https://api.vachana.ai/stt/v3");
assert.equal(request.headers.get("X-API-Key-ID"), "fixture");
const form = await request.formData();
assert.equal(form.get("model"), "prisma-v3.0");
assert.equal(form.get("language_code"), "indic-auto");
assert.equal(form.get("audio_file").name, "short.wav");
assert.deepEqual(new Uint8Array(await form.get("audio_file").arrayBuffer()), bytes);
