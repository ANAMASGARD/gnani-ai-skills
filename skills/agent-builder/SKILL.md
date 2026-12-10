---
name: agent-builder
description: >-
  Configure and test a hosted Gnani Agent Builder voice agent in the console. Use for templates, prompts, spoken turns, telephony settings and development-to-production promotion.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Configure a hosted agent

Use this workflow for the Gnani console. For an application that owns the media stream, use a self-hosted voice pipeline. For programmatic management, use the separately scoped Agent Builder Platform API.

## First conversation

1. In **Manage Agents → Create Agent**, choose a template or start from scratch. Give the agent a specific job, such as answering questions from a support policy.
2. In Development, choose the language, transcriber, LLM, voice and greeting from the console's available choices. Hosted provider identifiers can differ from the public Model API strings. Attach a trained knowledge base if the agent should answer from documents.
3. Write the system instructions around the goal, allowed actions, escalation condition and speaking style. Example for a balance inquiry demo: “Speak in the caller's chosen language. If the account lookup fails, explain that the balance is unavailable.” Use synthetic customer data in tests.
4. Define pre-call variables before referring to them in a [Jinja2 prompt](https://docs.gnani.ai/C03_Jinja.md). Try one populated value and one missing value. Validate both the rendered greeting and how it sounds. Use an action to collect a value learned during the conversation.
5. In **Test → Chat Window**, check the dialogue and knowledge answers. In **Test → Web-based (Voice)**, check pronunciation, silence and interruptions. Telephone tests place real calls. Use an explicitly authorized destination after OTP whitelisting.

## Settings that change call behavior

| Caller requirement | Console feature and test |
| --- | --- |
| Enter digits privately or reliably | Configure [DTMF](https://docs.gnani.ai/B01_DTMF.md). Test digit count, collection timeout and fallback. Keep PINs out of transcripts and reports. |
| Leave a short message on voicemail | Set [voicemail behavior](https://docs.gnani.ai/B03_Voicemail.md). Test the human-answer branch separately. |
| Switch languages on request | Enable and configure [language switching](https://docs.gnani.ai/C02_Language_Switch.md). Check the transcriber and voice after the switch. |
| Transfer to a specialist agent | Configure an [agent chain](https://docs.gnani.ai/M05_Chains.md), trigger condition and carried context. Test the handoff and the no-match path. |
| Take phone traffic | Configure [imported phone numbers](https://docs.gnani.ai/M16x_Import_Number.md) separately from [whitelisted test destinations](https://docs.gnani.ai/A04_Whitelisting.md). |

Organization environments progress from Development to Staging to Production. Promotion overwrites the target configuration. The [environment guide](https://docs.gnani.ai/F03_Env.md) documents no version history. Record what was tested and what will change before promoting. Templates, console promotion and phone provisioning need their own documented workflow. Do not derive REST endpoints from button names.

See [creating an agent](https://docs.gnani.ai/A02_Agent.md), [dynamic variables](https://docs.gnani.ai/B04_Dynamic_Variables.md) and [testing](https://docs.gnani.ai/A03_Testing.md).
