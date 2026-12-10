# Contributing

Start with the user request the skill should handle. Keep a skill independent of the rest of the checkout so copying one directory is sufficient to use it.

## Change a skill

1. Find the endpoint in [Gnani's index](https://docs.gnani.ai/llms.txt). Read its current request/response schema and [capability matrix](https://docs.gnani.ai/api/introduction/capability-matrix.md). For client-level behavior, inspect the released version. Record conflicts in the [source record](docs/SOURCES.md).
2. Use a lowercase hyphenated directory and matching frontmatter `name`. Describe the user intent in `description`, set `license: Apache-2.0`, and keep metadata values strings. For a new skill add its README row and realistic positive and neighboring evaluation prompts.
3. Keep the critical host, authentication, model and first usable request in `SKILL.md`. Link optional examples in the same skill's `references/`. Cite the canonical source beside version-sensitive details. Mark snippets requiring application context as fragments.
4. Test new behavior using public samples or synthetic data. Never commit keys, transcripts, private signed URLs, reference recordings or embeddings. Never put a privileged Platform key in a browser example.

## Run the same checks as CI

Requires Python 3.12, Git, Bash and Node.js 24+ with npm. Dependencies here are for maintainers.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tests/requirements.txt
python scripts/validate.py --install
python -m unittest discover -s tests -p 'test_*.py' -v
```

The validator invokes the reference specification validator, checks Markdown links and sample syntax, looks for obvious credential literals, and checks the catalog. `--install` uses isolated temporary consumers, disables telemetry and compares installed content after moving the source. For manual CLI validation use `skills-ref validate skills/speech-to-text` and `npx skills add . --list`.

Use the [evaluation cases and grader](tests/evals/README.md) for routing or generated-code changes. Compare the same requests against a fresh consumer without the pack and one with the changed skills. Record the model, what was actually executed, failures and corrections in [SKILLS_TEST_REPORT.md](SKILLS_TEST_REPORT.md).

## Optional live validation

Normal pull-request CI has no Gnani credentials. A maintainer may explicitly run a bounded, billable smoke on an authorized account. Export the appropriate `GNANI_API_KEY` through a private environment. For example, `python tests/live/smoke.py --live --case prisma-v3.0/rest` uses the public English sample. Running all cases creates **two batch jobs**, performs synthesis and calls the LLM. The full matrix needs FFmpeg and both speech and Evon entitlements. A run without entitlement is a blocked test. Report it as such.

The manual workflow can run a selected model check from reviewed code on the default branch using the `gnani-live` environment and its `GNANI_API_KEY` secret. It never runs on pull requests. Voice cloning requires an explicitly consented source. Hosted writes, phone calls and third-party integrations are outside this smoke test.

## Review source changes and publish

Run `python scripts/validate.py --sources` to compare the indexed Gnani documents against [the reviewed hashes](docs/gnani-sources.sha256). A change is a review signal. Compare the changed page, changelog, model matrix, SDK signatures or runtime MCP catalog as applicable. Change only affected guidance, update its metadata version, re-run its tests, and then replace the reviewed hash. Check [the specification](https://agentskills.io/specification) and [CLI](https://github.com/vercel-labs/skills) when changing packaging. No tool automatically rewrites the skills.

Review the whole diff, test report and license before requesting publication. Push or release only with authorization. After publication check public CLI discovery, one install in a clean consumer, and the actual skills.sh listing. If the repository transfers owners, verify remotes and redirects, install commands, maintainer permissions, skill metadata, links and directory discovery again. Directory statistics and ownership records require separate verification.
