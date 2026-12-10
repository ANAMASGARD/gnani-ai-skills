# Agent Builder endpoints

The server for the Agent Builder endpoints below is `https://api.inya.ai/platform`. For example `GET /v1/agents` resolves to `https://api.inya.ai/platform/v1/agents`. Use the operation's OpenAPI server plus its relative path. The Campaign Manager API is a separate group.

| Task | Routes relative to server | Key detail |
| --- | --- | --- |
| Manage agents | POST and GET `/v1/agents`. GET, PUT and DELETE `/v1/agents/{botId}`. | List response is `response.bots` with 1-based `pageNo`. Get Agent documents a development configuration. [Create](https://docs.gnani.ai/Platform/Create_Agent.md), [list](https://docs.gnani.ai/Platform/List_Agents.md), [get](https://docs.gnani.ai/Platform/Get_Agent.md), [update](https://docs.gnani.ai/Platform/Update_Agent.md), [delete](https://docs.gnani.ai/Platform/Delete_Agent.md). |
| Discover location and language | GET `/v1/agents/config/languages`, `.../regions`, `.../timezone/{regId}`. | Obtain the region ID before selecting a time zone. [Languages](https://docs.gnani.ai/Platform/Get_Languages.md), [regions](https://docs.gnani.ai/Platform/Get_Regions.md), [time zones](https://docs.gnani.ai/Platform/Get_Timezones.md). |
| Discover model configuration | GET `/v1/agents/config/llm_models`, `.../transcriber_config`, `.../tts_config`. | [LLM models](https://docs.gnani.ai/Platform/Get_LLM_Models.md), [transcribers](https://docs.gnani.ai/Platform/Get_Transcriber_Config.md), [voices/providers](https://docs.gnani.ai/Platform/Get_TTS_Config.md). Use supported `language` query values when selecting speech providers. |
| Validate Jinja prompt | POST `/v1/agents/prompt/validate` | Body field `systemPrompt`. Inspect the validation result before saving. [Schema](https://docs.gnani.ai/Platform/Validate_Prompt.md). |
| Manage FAQs | GET, POST, PUT and DELETE `/v1/agents/{botId}/faqs`. POST `.../faqs/import`. GET `/v1/agents/faqs/sample`. | [List](https://docs.gnani.ai/Platform/List_FAQs.md) uses a query environment. [Add](https://docs.gnani.ai/Platform/Add_FAQs.md) includes `botId`, `environment` and `faq` in JSON. [Update](https://docs.gnani.ai/Platform/Update_FAQ.md) selects an FAQ in the body. Check [delete](https://docs.gnani.ai/Platform/Delete_FAQs.md), [sample](https://docs.gnani.ai/Platform/FAQ_Sample.md) and [import](https://docs.gnani.ai/Platform/Import_FAQs.md) separately. |
| Initiate a real test call | POST `/v1/agents/{botId}/trigger_call?environment=development` | Requires a whitelisted destination and explicit call authorization. [Request fields](https://docs.gnani.ai/Platform/Trigger_Call.md). |
| Conversations and widgets | `/v1/conversations/...`, `/v1/agents/{botId}/chat-sdk-config`, `.../chat-sdk-icon` | Distinct permissions and read/write schemas. See [Platform API groups](https://docs.gnani.ai/Platform/platform-introduction.md). |

## Server-side provider discovery

The example lists the TTS configuration applicable to Hindi and English. It performs one read without changing the agent.

```javascript
const url = new URL("https://api.inya.ai/platform/v1/agents/config/tts_config");
for (const language of ["hi-IN", "en-IN"]) url.searchParams.append("language", language);
const r = await fetch(url, { headers: { "x-api-key": process.env.GNANI_PLATFORM_API_KEY },
  signal: AbortSignal.timeout(20000) });
if (!r.ok) throw new Error("Platform HTTP " + r.status);
const { status, response } = await r.json();
if (status !== "success" || !response) throw new Error("Missing provider configuration");
```
