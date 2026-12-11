![Install Gnani AI Agent Skills with npx skills add ANAMASGARD/gnani-ai-skills](docs/assets/gnani-ai-skills-banner.png)

# Gnani AI Agent Skills

Fourteen independently maintained skills for coding assistants working with Gnani AI. Each skill gives the request a developer needs to get right, explains where the contract changes by model or transport, and links to the official endpoint and tested examples. Install a single skill or the whole pack.

Browse [all 14 skills on skills.sh](https://www.skills.sh/anamasgard/gnani-ai-skills) or use the GitHub install command below.

## Pick the right surface

| If you want to… | Start here |
| --- | --- |
| Build your own speech or chat application | Use the [Model APIs](https://docs.gnani.ai/api/introduction/introduction.md) with a server-side Model API key from the [Gnani dashboard](https://app.gnani.ai/voice). Entitlements can differ by model. |
| Have Gnani run a conversation | Configure a hosted agent in [Agent Builder](https://docs.gnani.ai/introduction.md). |
| Manage those hosted agents from code | Use the [Agent Builder Platform API](https://docs.gnani.ai/Platform/platform-introduction.md) at `api.inya.ai/platform` with a separately scoped Platform key. |
| Perform a speech action from an assistant | Connect the local [runtime MCP](https://docs.gnani.ai/mcp/introduction.md). Installing this pack alone does not connect a server or grant API access. |

## Install

Run this command in the project where you want to use the skills. The installer lets you choose skills and assistants.

```bash
npx skills add ANAMASGARD/gnani-ai-skills
```

You can also preview the catalog, select one skill or install all fourteen for Codex.

```bash
npx skills add ANAMASGARD/gnani-ai-skills --list
npx skills add ANAMASGARD/gnani-ai-skills --skill speech-to-text
npx skills add ANAMASGARD/gnani-ai-skills --agent codex --skill '*' --yes
```

Quote the wildcard to install every skill. To test a local checkout, substitute its absolute path for the GitHub source and run the command from a separate consumer project. Installation checks cover Codex, Claude Code, Cursor, Windsurf, GitHub Copilot, Gemini CLI and Cline. [The test report](SKILLS_TEST_REPORT.md) distinguishes installation from agent execution and live API tests. The [directory FAQ](https://www.skills.sh/docs/faq) explains how consenting users’ installs contribute to listing and ranking. See the [Skills CLI reference](https://skills.sh/docs/cli) for more options.

## Catalog

| Skill | When to use it |
| --- | --- |
| [speech-to-text](skills/speech-to-text/SKILL.md) | Transcribe a clip, a live microphone or a batch of files with Prisma v2.5/v3.0. |
| [text-to-speech](skills/text-to-speech/SKILL.md) | Produce playable audio with Timbre v2.5/v3.0 over REST, SSE or WebSocket. |
| [chat](skills/chat/SKILL.md) | Use Evon v3.5 Chat Completions, visible text streams, tool calls and JSON schemas. |
| [voice-cloning](skills/voice-cloning/SKILL.md) | Turn an authorized recording into a Vachana VC v1 embedding and synthesize speech. |
| [voice-agents](skills/voice-agents/SKILL.md) | Wire Prisma, Evon and Timbre into a self-hosted LiveKit or Pipecat conversation. |
| [gnani-mcp](skills/gnani-mcp/SKILL.md) | Connect an assistant to the docs server or perform a supported live speech/batch action. |
| [agent-builder](skills/agent-builder/SKILL.md) | Configure, test and promote a hosted voice agent in the console. |
| [agent-builder-api](skills/agent-builder-api/SKILL.md) | Manage hosted agents, providers, prompts and FAQs with scoped Platform REST requests. |
| [agent-integrations](skills/agent-integrations/SKILL.md) | Connect hosted knowledge, actions, CRM, messaging and post-call webhooks. |
| [conversation-analytics](skills/conversation-analytics/SKILL.md) | Find call logs, transcripts, recordings and aggregate production statistics. |
| [chat-widget](skills/chat-widget/SKILL.md) | Manage origins and appearance, then integrate a deployment-supplied embed in a website. |
| [gnani-python-sdk](skills/gnani-python-sdk/SKILL.md) | Select the right released Python client and handle differences between its methods and the wire API. |
| [indian-languages](skills/indian-languages/SKILL.md) | Choose locales, scripts and normalization across recognition, synthesis and language switching. |
| [gnani-api-debugging](skills/gnani-api-debugging/SKILL.md) | Isolate credential, scope, format, streaming or job failures before retrying. |

## Documentation and verification

Use [Gnani's documentation index](https://docs.gnani.ai/llms.txt) to find the current Markdown page, or search it with the keyless [documentation MCP](https://docs.gnani.ai/mcp). In Context7, query `/websites/gnani_ai` for a specific contract and `/vercel-labs/skills` for installation behavior. The skills include their essential instructions locally and work without either service.

The [source record](docs/SOURCES.md) maps every skill to its evidence and explains known disagreements. The [verification report](SKILLS_TEST_REPORT.md) records what was exercised. To validate a checkout use `python scripts/validate.py --install` after installing the test requirements in [CONTRIBUTING.md](CONTRIBUTING.md).

This community project follows the [Agent Skills specification](https://agentskills.io/specification). It is independently authored, unaffiliated with Gnani AI and licensed under [Apache-2.0](LICENSE).
