---
name: chat-widget
description: >-
  Configure and embed a Gnani hosted agent's chat widget in HTML, React or Next.js. Use for allowed origins, launcher styling and keeping Platform management keys out of the browser.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Configure a hosted chat widget

There are two pieces to a working embed. A server-side Platform call manages the agent's widget settings. The website needs a public embed snippet or asset supplied for that agent. The documented configuration response contains appearance and access settings. It does not supply a general-purpose browser SDK initializer.

## Inspect the target environment

Run on a server with an `agents`-scoped Platform key. These example environment variable names are local conventions.

```javascript
const id = encodeURIComponent(process.env.GNANI_TEST_BOT_ID);
const url = new URL("https://api.inya.ai/platform/v1/agents/" + id + "/chat-sdk-config");
url.searchParams.set("environment", "development");
const r = await fetch(url, { headers: { "x-api-key": process.env.GNANI_PLATFORM_API_KEY },
  signal: AbortSignal.timeout(20000) });
if (!r.ok) throw new Error("Widget configuration HTTP " + r.status);
const { response } = await r.json();
console.log(response.chatSdkConfig.enabled, response.chatSdkConfig.allowedOrigins);
```

Read first. An authorized `PUT /v1/agents/{botId}/chat-sdk-config` takes a nested `chatSdkConfig` object. Use `enabled` to turn the widget on or off and `allowedOrigins` for exact website origins, including the scheme and non-default port. Preserve existing entries when adding one. Verify the target before writing. The GET documents an environment query, while the PUT schema only documents the bot ID. Do not assume a query parameter protects a production write.

`windowCustomizations` styles the conversation window. `widgetCustomizations.buttonStyles` controls the launcher. Inspect existing `quickActions` or nullable controls before editing. The [icon endpoint](https://docs.gnani.ai/Platform/Upload_Chat_SDK_Icon.md) accepts multipart `file`, immediately applies the launcher image and returns `response.fileUrl`. Treat an upload as a widget change. The update requires a developer or org admin role.

## Add it to the page

Obtain the deployment's **public embed snippet** through the agent owner or Gnani. The indexed [GET](https://docs.gnani.ai/Platform/Get_Chat_SDK_Config.md) and [PUT](https://docs.gnani.ai/Platform/Update_Chat_SDK_Config.md) references establish the management API. They do not document a universal script URL, npm package, iframe URL or global initializer. If the snippet is unavailable, stop at verified server configuration and identify that missing input.

See [embedding in HTML, React and Next.js](references/embed.md) for placement and diagnostics. Never ship a Platform key in HTML, a client component, an exposed environment variable or a browser request.
