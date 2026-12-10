---
name: chat
description: >-
  Build Gnani Evon v3.5 chat completions, streaming text, validated JSON or a function-calling loop with OpenAI-compatible Python or JavaScript clients. Use for LLM application code.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Chat with Evon

Point the OpenAI client at **`https://api.vachana.ai/v1`** and supply the Gnani Model API key. The complete HTTP route is `POST /v1/chat/completions`. This endpoint accepts `Authorization: Bearer` or `X-API-Key-ID`. The OpenAI client supplies the Bearer header. The Python example also sends `X-API-Key-ID`, following the released Gnani wrapper. Use the same key for both headers because `X-API-Key-ID` takes precedence. Use `evon-v3.5` and the Chat Completions interface. Do not infer support for other OpenAI endpoints.

```python
import os
from openai import OpenAI

key = os.environ["GNANI_API_KEY"]
with OpenAI(api_key=key, base_url="https://api.vachana.ai/v1",
            default_headers={"X-API-Key-ID": key}, timeout=30, max_retries=0) as client:
    result = client.chat.completions.create(
        model="evon-v3.5", stream=False, reasoning_effort="none", max_tokens=96,
        messages=[{"role": "system", "content": "Answer in one sentence."},
                  {"role": "user", "content": "What is a monsoon?"}],
    )
    if result.choices[0].finish_reason == "stop":
        print(result.choices[0].message.content)
```

The application supplies the message history on each call. Keep the system instructions, user turns, assistant tool calls and corresponding tool results together when trimming history.

## Stream user-visible text in Node.js

Install the `openai` package and run this as a server-side ES module.

```javascript
import OpenAI from "openai";
const client = new OpenAI({ apiKey: process.env.GNANI_API_KEY,
  baseURL: "https://api.vachana.ai/v1", timeout: 30000, maxRetries: 0 });
const stream = await client.chat.completions.create({
  model: "evon-v3.5", stream: true, stream_options: { include_usage: true },
  reasoning_effort: "none", max_tokens: 96,
  messages: [{ role: "user", content: "Say hello in Kannada." }],
});
for await (const part of stream) {
  const text = part.choices[0]?.delta?.content;
  if (text) process.stdout.write(text);
}
```

- Set `stream=False` explicitly when you want one JSON response. The endpoint documents that default, and the released Gnani Python wrapper sends it explicitly for compatibility.
- Raw SSE ends at `data: [DONE]`. A usage-only chunk can have empty `choices`. Accumulate visible `delta.content` for display or TTS. Never speak the separate reasoning field.
- Thinking consumes the output budget. `reasoning_effort="none"` disables it. `minimal`, `low`, `medium` and `high` leave it enabled. If supplied, `enable_thinking` takes precedence. A zero reasoning budget does not turn thinking off.
- Use `max_tokens` (also documented as `max_completion_tokens`), `temperature` and `top_p` as needed. On Free/PAYG the documented context is 64K and output at most 16K. Check [current limits](https://docs.gnani.ai/api/LLM/limits.md) for the account. A `length` finish can truncate JSON. A `content_filter` finish can withhold it.
- For tool calls or typed results, use [the tool round trip and JSON reference](references/tools-and-json.md). Validate function arguments before invocation and validate structured output before application use.

See [Chat Completions](https://docs.gnani.ai/api/LLM/chat-completions.md), [thinking](https://docs.gnani.ai/api/LLM/thinking.md) and [streaming](https://docs.gnani.ai/api/LLM/streaming.md).
