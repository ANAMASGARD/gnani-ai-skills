---
name: agent-builder-api
description: >-
  Use the Gnani hosted Agent Builder Platform REST API to discover provider configurations or manage agents, prompts, FAQs and authorized test calls. Use for server-side management code and scoped Platform credentials.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Manage hosted agents through the Platform API

Use **`https://api.inya.ai/platform`** plus the endpoint's **`/v1/...`** path exactly once. Send a dedicated Platform credential in **`x-api-key`**. The examples call this server-side environment variable `GNANI_PLATFORM_API_KEY` by local convention. Do not send a speech key to this host. Agent configuration requires the `agents` permission.

## Start with a read

```bash
curl --fail-with-body --max-time 20 \
  -H "x-api-key: $GNANI_PLATFORM_API_KEY" \
  https://api.inya.ai/platform/v1/agents/config/languages
```

To list agents by page in Python, use the agents endpoint.

```python
import os
import requests

r = requests.get("https://api.inya.ai/platform/v1/agents",
                 headers={"x-api-key": os.environ["GNANI_PLATFORM_API_KEY"]},
                 params={"pageNo": 1, "pageSize": 10}, timeout=20)
r.raise_for_status()
body = r.json()
print(body["status"], body["requestId"])
```

Keep the envelope's `requestId` for support. The result is nested in `response`. An invalid key and a key without the necessary permission have different fixes (401 and 403).

## Configure only what the account supports

1. Discover languages, regions, region-specific time zones and provider options before building a create/update payload. Repeat the query key `language` for multiple languages where documented.
2. Create an agent only when requested. Keep the returned `response.botId`. Read that bot's configuration before any update. Supply only the fields you intend to change and preserve unrelated nested settings.
3. Use `POST /v1/agents/prompt/validate` with `{"systemPrompt":"Hello {{ name }}"}`. Inspect `response.isValidTemplate` and extracted variables. A valid template still needs application values.
4. Environment placement is operation-specific. For example, a test call uses a query parameter and FAQ creation uses a body field. Specify `development` where the operation supports it. Copying that parameter onto an undocumented route does not isolate a change.
5. Deletion is permanent. Placing a test call has an external effect. Confirm the target and explicit authorization for the action. For tests use fixtures, or a read-only development resource where permitted.

Use the [endpoint inventory and Node example](references/platform.md) for exact verbs and paths. The [platform introduction](https://docs.gnani.ai/Platform/platform-introduction.md) and [error reference](https://docs.gnani.ai/Platform/Error_Reference.md) describe the scoped key and envelopes.
