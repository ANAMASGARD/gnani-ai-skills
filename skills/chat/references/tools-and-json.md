# Tool calls and JSON replies

## Complete one read-only tool round trip

Run with the OpenAI Python SDK and a Gnani key entitled to Evon. The only tool is a local fixture. The example intentionally permits one tool round and validates every call before execution.

```python
import json
import os
from openai import OpenAI

schema = {"type": "object", "properties": {"sku": {"type": "string", "enum": ["A7"]}},
          "required": ["sku"], "additionalProperties": False}
tools = [{"type": "function", "function": {"name": "stock", "description": "Look up a demo SKU",
                                            "parameters": schema}}]
history = [{"role": "user", "content": "Is A7 in stock? Look it up."}]
key = os.environ["GNANI_API_KEY"]
with OpenAI(api_key=key, base_url="https://api.vachana.ai/v1",
            default_headers={"X-API-Key-ID": key}, timeout=30, max_retries=0) as client:
    create = client.chat.completions.create
    opts = {"model": "evon-v3.5", "stream": False, "reasoning_effort": "none", "max_tokens": 160}
    first = create(**opts, messages=history, tools=tools, tool_choice="required")
    message = first.choices[0].message
    calls = message.tool_calls or []
    if not calls:
        raise ValueError("Expected a stock lookup")
    history.append({"role": "assistant", "content": message.content,
                    "tool_calls": [c.model_dump(exclude_none=True) for c in calls]})
    for call in calls:
        if call.type != "function" or call.function.name != "stock":
            raise ValueError("Unexpected tool")
        args = json.loads(call.function.arguments)
        if args != {"sku": "A7"}:
            raise ValueError("Invalid stock arguments")
        history.append({"role": "tool", "tool_call_id": call.id,
                        "content": json.dumps({"available": True})})
    final = create(**opts, messages=history)
    if final.choices[0].finish_reason != "stop":
        raise ValueError("Incomplete answer")
    print(final.choices[0].message.content)
```

Inspect `message.tool_calls` even if `finish_reason` is `stop` for a forced tool. `tool_choice="required"` is documented for exactly one tool. Use the named object form to force one tool among several. `parallel_tool_calls` permits multiple calls in a response. Match **each** result to its original ID. Limit rounds explicitly and protect side effects from duplicate calls.

## Assemble streamed arguments

A tool call can span several events and several calls can interleave. This function consumes an OpenAI SDK stream for one choice. It returns records for the same allowlist/validation step as above. Refuse incomplete streams before executing any tool.

```python
def assemble_calls(stream):
    calls, completed = {}, False
    for chunk in stream:
        if not chunk.choices:
            continue
        choice = chunk.choices[0]
        for delta in choice.delta.tool_calls or []:
            item = calls.setdefault(delta.index, {"id": "", "name": "", "arguments": ""})
            if delta.id:
                item["id"] = delta.id
            if delta.function:
                item["name"] += delta.function.name or ""
                item["arguments"] += delta.function.arguments or ""
        if choice.finish_reason in ("stop", "tool_calls"):
            completed = True
    if not completed or any(not c["id"] or not c["name"] for c in calls.values()):
        raise ValueError("Incomplete tool stream")
    return [calls[i] for i in sorted(calls)]
```

## Validate structured output

For JSON mode set `response_format={"type":"json_object"}` and ask for JSON in the prompt. To constrain the keys use `json_schema`. This fragment uses the configured `create` function and `opts` from the first example inside the client context.

```python
shape = {"type": "object", "properties": {"intent": {"type": "string",
         "enum": ["return", "other"]}}, "required": ["intent"], "additionalProperties": False}
result = create(**opts, messages=[{"role": "user", "content": "Classify as JSON: return this item"}],
                response_format={"type": "json_schema", "json_schema":
                                 {"name": "intent", "strict": True, "schema": shape}})
choice = result.choices[0]
if choice.finish_reason != "stop" or not choice.message.content:
    raise ValueError("Missing or incomplete JSON")
value = json.loads(choice.message.content)
if not isinstance(value, dict) or set(value) != {"intent"} or value["intent"] not in ("return", "other"):
    raise ValueError("Unexpected intent")
```

See [tool calling](https://docs.gnani.ai/api/LLM/tool-calling.md) and [JSON output](https://docs.gnani.ai/api/LLM/structured-outputs.md) for current support and restrictions.
