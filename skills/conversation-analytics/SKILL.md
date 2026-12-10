---
name: conversation-analytics
description: >-
  Read Gnani hosted-agent call logs, individual transcripts and recordings, dispositions or aggregate call statistics. Use for scoped conversation queries and troubleshooting development or action logs.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Inspect hosted conversations

Use a server-side Platform key with the `conversations` permission in `x-api-key` on `https://api.inya.ai/platform`. Here `GNANI_PLATFORM_API_KEY` is a local variable name. Limit queries to the authorized agent, environment and time range. Transcripts and MP3s can contain personal data.

| Question | Operation (relative to the base) | Result |
| --- | --- | --- |
| Which calls match my filters? | **POST** `/v1/conversations/logs` | `response.data[]` with `conversationId`. Put `botId` and `environment` in the query, pagination and filters in JSON. |
| What happened on one call? | **GET** `/v1/conversations/{conversationId}/stats` | `utteranceAnalytics` contains the turns. `callStatus` describes telephony. `overallCallDisposition` is the business outcome code. |
| May I play this one authorized recording? | **GET** `/v1/conversations/{conversationId}/audio` | An audio stream/download. Check status and content type before saving MP3 bytes. |
| How many calls connected across a period? | **POST** `/v1/conversations/stats` | Aggregate production data. IST date range and grouping. No development/staging filter or transcripts. |

## Find one page of development calls

This Python example reads identifiers from an explicitly selected test agent. It does not print transcript text.

```python
import os
import requests

r = requests.post("https://api.inya.ai/platform/v1/conversations/logs",
                  headers={"x-api-key": os.environ["GNANI_PLATFORM_API_KEY"]},
                  params={"environment": "development", "botId": os.environ["GNANI_TEST_BOT_ID"]},
                  json={"pageNo": 1, "pageSize": 5}, timeout=20)
r.raise_for_status()
page = r.json()["response"]
ids = [row["conversationId"] for row in page["data"]]
print(len(ids))
```

Start at page 1. Use `filter.startDate` with `filter.endDate` in ISO 8601, and optionally `filter.callStatus`. Bound pagination using `totalPages` and the requested window. A log row can omit a transcript. Fetch single-call Stats only for the authorized ID. Keep the optional `callSummary.disposition` label distinct from the business code.

For [aggregate statistics](https://docs.gnani.ai/Platform/Aggregated_Stats.md) use top-level `startDate` and `endDate` as YYYY-MM-DD, up to 93 days. The endpoint requires an org admin or developer with the conversations permission. Use `granularity` and `groupBy` for breakdowns. Do not expect the development fixture to appear in totals.

In the console, [conversation logs](https://docs.gnani.ai/E01_Conversational_Logs.md) show calls, [development logs](https://docs.gnani.ai/E02_Dev_Logs.md) help trace agent behavior, and [action logs](https://docs.gnani.ai/E04_Action_Logs.md) help isolate a failed integration. [Agent analytics](https://docs.gnani.ai/E03_Agent_Analytics.md) provides the dashboard view. See [log filters](https://docs.gnani.ai/Platform/Get_Conversation_Logs.md), [per-call stats](https://docs.gnani.ai/Platform/Get_Conversation_Stats.md) and [audio](https://docs.gnani.ai/Platform/Stream_Conversation_Audio.md).
