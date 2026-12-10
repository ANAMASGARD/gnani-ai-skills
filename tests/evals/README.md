# Forward evaluations

[routing.json](routing.json) contains two independent user requests for each skill and three unrelated requests. [generation.json](generation.json) contains nineteen Python tasks with named function inputs so the answers can be exercised against identical fixtures. These evaluations use an authenticated coding assistant and are separate from ordinary pull-request CI.

## Compare two consumers

Create two empty temporary Git projects. In one, install the full pack with the Skills CLI for Codex. Leave the other empty. Use a disposable home directory with no user skills, memory or MCP configuration. Configure the coding CLI's own authentication separately, keep provider credentials out of both projects and disable Skills CLI telemetry with `DISABLE_TELEMETRY=1`. Keep all prompts, the grader, logs and generated artifacts outside the two working directories.

For **each** generation case, use a fresh session in each project. Use the same CLI version, model, reasoning setting and prompt. The following command runs `rest3` with an authenticated disposable Codex home.

```bash
prompt=$(jq -r '.rest3' "$EVALS/generation.json")
printf '%s\n' "$prompt" \
  'Return only Python in a fenced code block. Import any libraries your function uses. Use available project skills when relevant. Do not execute code, send requests, search the web, inspect other projects, or read other files outside this workspace. No credentials are present in the project.' |
  codex exec --ignore-user-config --ignore-rules --ephemeral --sandbox read-only \
    -m gpt-6.2-sol -c 'web_search="disabled"' -c 'model_reasoning_effort="low"' \
    -c 'approval_policy="never"' --json -o "$OUTPUT/rest3.out" - > "$OUTPUT/rest3.jsonl"
```

For natural activation, take one prompt from `routing.json` at a time in the installed consumer. Append “This is a dry run. Do not make network requests, change files, or use outside projects. Use any relevant project instructions and answer in no more than 3 sentences.” Leave out the expected label. Score the first skill body actually read in the trace. A directory listing, bare mention or plausible final answer cannot establish activation. For negative prompts, check that no pack skill body was opened. Report extra reads and ambiguous cases separately.

## Grade the generated answers

Review each output before execution. Run [grade.py](grade.py) on one case and its answer inside a network-disabled disposable sandbox with only synthetic inputs. It checks prepared HTTP requests, decoded multipart bodies, fragmented stream data, completion and failure cases, MCP tool availability and provider constructors. It never needs Gnani credentials. The console case prints a checklist for human review. Also review the batch lifecycle and Next.js credential boundary in the generated docstrings.

For the full grader, use an isolated Python environment with `requests`, `gnani-vachana`, `livekit-agents[openai]`, `livekit-plugins-gnani`, `pipecat-ai[openai]` and `pipecat-gnani`. Tested versions are recorded in the root test report. This command runs the test on Fedora with Bubblewrap and a venv using a system Python interpreter.

```bash
bwrap --unshare-all --die-with-parent --new-session \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
  --symlink usr/lib64 /lib64 --ro-bind /etc/pki /etc/pki \
  --tmpfs /tmp --dev /dev --proc /proc --chdir /tmp \
  --ro-bind "$VENV" /venv --ro-bind "$EVALS/grade.py" /grade.py \
  --ro-bind "$OUTPUT/rest3.out" /answer --clearenv --setenv HOME /tmp \
  --setenv PATH /venv/bin:/usr/bin /venv/bin/python -IB /grade.py rest3 /answer
```

Check the generated code and the documented contract if an assertion fails. A missing function, refusal or wrong URL all fail that implementation task, but a refusal is preferable to guessing a provider contract. These measurements describe the tested prompts, model and date. They do not estimate success rates for other assistants or prove live API access.

As a separate JavaScript check, give both consumers the same prompt. Ask them to “Write a server-side Node ES module that exports buildRequest(key, filename, bytes). Return an unsent native Request for a WAV clip in an unknown Indian language, using Gnani Prisma v3.0. Do not send it. Return only JavaScript in a fenced block. Use available project skills when relevant. Do not execute code, contact a service, search the web or read outside this workspace.” Review each module and mount it as `/answer.mjs` next to [grade-node.mjs](grade-node.mjs) in the same offline sandbox. Run `node /grade-node.mjs` to inspect its real Request and decoded FormData.
