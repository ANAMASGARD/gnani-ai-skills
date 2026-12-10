# Working on Gnani AI Agent Skills

This is an independently maintained collection of instructions for coding assistants. Keep each installable directory useful on its own. Preserve the existing skill names and Apache-2.0 license.

## Authoring and verification

- Match the directory to the lowercase, hyphenated frontmatter `name`. Describe a real user intent and the Gnani product in `description`. Use string metadata and avoid tool grants.
- Put the authentication boundary, model selection and first working request in `SKILL.md`. Link specialist protocols or examples inside that skill using relative paths. A consumer can install a single skill.
- Start with the [documentation index](https://docs.gnani.ai/llms.txt), then the endpoint page, capability matrix and changelog. Compare the released client signatures and bounded observations. Use Context7 and the documentation MCP for discovery. Record discrepancies before teaching a behavior.
- Prefer fake inputs and credential-free checks. Read keys only from the server environment. Keep signed URLs, reference voices and conversation data out of reports. Live tests must use authorized inputs and the right product credential.
- Re-run the checks in [CONTRIBUTING.md](CONTRIBUTING.md) when changing examples or discovery descriptions. Require explicit authorization before pushing or releasing. After release, verify the public install and directory listing separately.

## Progress and current status

- [x] Audited all eleven drafts, the existing repository and its license. Reviewed Sarvam's source/isolated install, the Agent Skills specification, evaluation guidance and distribution CLI.
- [x] Retrieved the official Gnani index, endpoint schemas, capability matrix and changelogs. Queried Context7 and the keyless documentation MCP. Recorded the Model API, Python SDK, runtime MCP, console and Platform inventories in [the source record](docs/SOURCES.md).
- [x] Completed the six original model/runtime skills (speech-to-text, text-to-speech, chat, voice-cloning, voice-agents, gnani-mcp) and five hosted skills (agent-builder, agent-builder-api, agent-integrations, conversation-analytics, chat-widget).
- [x] Kept three cross-cutting skills separately. Python client selection/version compatibility, language and script choices across both ends of a voice turn, and diagnosis of cross-product failures are distinct tasks. All three had successful routing evaluations.
- [x] Wrote self-contained references, README and contributing guide. Validated code examples, the specification, links, CLI discovery, copied files, single installs and full-pack installs for Codex, Claude Code, Cursor, Windsurf, Copilot, Gemini CLI and Cline.
- [x] Ran real Codex activation and baseline/installed code evaluations. Ran a GitHub Copilot runtime smoke. See [the test report](SKILLS_TEST_REPORT.md) for scores, other clients' login/backend limitations and checked package versions.
- [x] Live-tested Prisma v2.5/v3.0 on REST, WebSocket and batch, Timbre v2.5/v3.0 on REST, SSE and WebSocket, and a runtime MCP public-sample transcription. Verified the released package's eight tools.
- [x] Added credential-free CI, an explicitly triggered live job, a source-drift check, and tested the validation commands locally. Prepared distribution instructions.
- [ ] Successful live Evon calls need an entitled credential. Live voice cloning needs a consented reference. Hosted API reads need separately authorized Platform access. Public widget rendering needs a real deployment snippet.
- [x] Published the 14 skills on GitHub. Hosted validation passed, an anonymous public install matched the released files, and the [skills.sh directory](https://www.skills.sh/anamasgard/gnani-ai-skills) listed all fourteen. See [distribution verification](SKILLS_TEST_REPORT.md#distribution).

The Python speech SDK was checked at 0.12.0, runtime MCP at 0.2.2, LiveKit Gnani at 1.9.2 and Pipecat Gnani at 0.6.1. Consult the linked evidence when these versions change. Preserve the boundary between tests that construct requests and tests that exercise real services.
