# Connect a client

For **documentation** use a remote HTTP MCP server at `https://docs.gnani.ai/mcp`. For **inference** use a local stdio command `uvx gnani-mcp` (Python ≥3.10), or point the client at the installed `gnani-mcp` executable in a virtual environment. Keep runtime and documentation entries under different names.

## Codex and Claude Code

These commands register servers. Run in the desired client only when configuring it.

```bash
codex mcp add gnani-docs --url https://docs.gnani.ai/mcp
codex mcp add gnani -- uvx gnani-mcp
```

```bash
claude mcp add --transport http gnani-docs https://docs.gnani.ai/mcp
claude mcp add gnani -- uvx gnani-mcp
```

The runtime process needs `GNANI_API_KEY` for paid operations. Supply it via a private client environment or the documented user-only `~/.gnani/credentials` file (`api_key = …`, mode 0600 on Unix). Some GUI clients do not inherit a terminal environment. A stale process environment overrides the file. Restart the runtime after changing it. Never put a literal key in a repository config, CLI history or chat. The documentation server needs neither key nor credentials file.

## Editors and other clients

This credential-free runtime entry uses the per-user credentials file for inference:

```json
{"mcpServers":{"gnani":{"command":"uvx","args":["gnani-mcp"]}}}
```

| Client | Where the entry goes |
| --- | --- |
| Cursor | `.cursor/mcp.json` in the project or the user's `~/.cursor/mcp.json`. Add the stdio record under `mcpServers`. |
| Claude Desktop | Open Settings → Developer → Edit Config. Add the same `mcpServers` entry, then fully restart the app. |
| Windsurf | In Cascade's MCP settings open the raw config and add the `mcpServers` entry. Refresh the server list. |
| Zed | In settings use `context_servers` as the parent of the named command/args record. See [Zed's MCP guide](https://zed.dev/docs/ai/mcp). |
| VS Code | In `.vscode/mcp.json` use `{"servers":{"gnani":{"type":"stdio","command":"uvx","args":["gnani-mcp"]}}}`. See [VS Code MCP servers](https://code.visualstudio.com/docs/agent-customization/mcp-servers). |
| Gemini CLI | Add the stdio entry under `mcpServers` in `.gemini/settings.json`. Inspect with `gemini mcp list`. See [Gemini CLI MCP](https://geminicli.com/docs/tools/mcp-server/). |
| Cline | Open the Cline MCP configuration and add the `mcpServers` entry. Leave inference tools out of auto-approval. See [Cline's examples](https://docs.cline.bot/mcp/mcp-overview). |
| Continue | Place the above JSON in `.continue/mcpServers/mcp.json` for the workspace, or use its native YAML format. See [Continue's MCP guide](https://docs.continue.dev/customize/deep-dives/mcp). |

If the client cannot find `uvx`, supply its absolute local path. Check server initialization and `tools/list` first. Then call `gnani_tts_list_voices` for a local catalog check. Set `GNANI_MCP_BASE_PATH` if synthesized files should land in a project-specific folder. Verify the destination and permissions before calling synthesis. Failed, timed-out batch calls may already have created a job.

The general [Build with AI](https://docs.gnani.ai/api/introduction/build-with-ai.md) overview mentions cloning. The [detailed runtime reference](https://docs.gnani.ai/mcp/introduction.md) and the 0.2.2 server's actual schema list only the eight tools in the main skill. Recheck discovery after an upgrade.
