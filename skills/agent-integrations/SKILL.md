---
name: agent-integrations
description: >-
  Connect Gnani hosted agents to knowledge bases, FAQs, actions, HTTP integrations, CRM, SMS, email or post-call webhooks. Use for console setup, variable mapping and safe integration testing.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Connect a hosted agent to data and actions

Start with the direction of the data. A knowledge answer, an action during a call and a post-call notification have different configuration and failure modes.

| Need | Gnani surface | First useful test |
| --- | --- | --- |
| Answer from documents or a public site | Console **Knowledge Base → Add Knowledge Base**. Select files or URL pages, train, then link the KB to the agent. | Ask a synthetic question with a known answer and one outside the source. Refresh and retrain after a source change. |
| Maintain a small set of approved answers | Agent FAQs via the console or [FAQ API](https://docs.gnani.ai/Platform/Add_FAQs.md). Supply language, question variants and answer. | List the target environment's FAQs and check the matched answer. |
| Look up or change external data mid-call | [Custom HTTP integration](https://docs.gnani.ai/D05_Custom.md) attached to an [action](https://docs.gnani.ai/M04_Actions.md). | Point the development agent at a fixture endpoint. Test success, missing fields and timeout. |
| Deliver results after hangup | Agent configuration's [post-call webhook](https://docs.gnani.ai/Platform/Update_Agent.md#post-call-webhook). | Replay a synthetic payload into the receiver. Deduplicate on a stable call identifier before writing to a CRM. |

## Design a lookup

For a delivery-status lookup, keep a pre-call customer identifier separate from an order ID collected by the agent. Define the action's input variables, HTTP method, HTTPS URL, headers, parameters and response mapping in the console. Map just the returned status into the dialogue. Give the agent a fallback for a missing order or unreachable service. Do not let it announce success before the action result arrives.

Use a server-managed secret in the integration configuration. Do not insert credentials into a system prompt, a caller-controlled URL or a transcript. [Dynamic variables](https://docs.gnani.ai/B04_Dynamic_Variables.md) personalize a call, while [agent chaining](https://docs.gnani.ai/M05_Chains.md) transfers control to another agent.

For a post-call HTTP callback, `hasPostCallTrigger` enables the feature and `postCallTriggerAPIConfig` holds the method, URL and optional headers. Verify with a scoped server-side Platform key (`x-api-key`, `https://api.inya.ai/platform`). Keep external action credentials separate. Use an idempotent receiver and record only redacted correlation IDs.

The console documents [Twilio SMS](https://docs.gnani.ai/D01_Twilio_SMS.md), [Zoho CRM](https://docs.gnani.ai/D02_Zoho_CRM.md), [MailSend](https://docs.gnani.ai/D03_MailSend_Email.md), [Zoho tickets](https://docs.gnani.ai/D04_Zoho_Ticket.md) and [Webex Contact Center](https://docs.gnani.ai/D06_Webex.md). Use the provider's setup flow. An available console integration does not imply a public provisioning API. Never use real recipients, tickets or customer records for routine validation.

See [KB import and training](https://docs.gnani.ai/A01_KB.md) and [integration setup](https://docs.gnani.ai/M03_Integrations.md).
