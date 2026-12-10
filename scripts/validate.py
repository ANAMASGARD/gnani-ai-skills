"""Validate the skill pack. Optional installation and source checks use the network."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urldefrag, urlsplit
from urllib.request import urlopen

from skills_ref import read_properties, validate

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DOCS = "https://docs.gnani.ai/"
SNAPSHOT = ROOT / "docs/gnani-sources.sha256"
FENCE = re.compile(r"^```([\w-]*)[^\n]*\n(.*?)^```\s*$", re.M | re.S)
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\n]*)\)")
TOKEN = re.compile(r"(?:\b(?:sk-|gh[pousr]_|github_pat_)[A-Za-z\d_-]{20,}|"
                   r"""(?:GNANI(?:_PLATFORM)?_API_KEY|X-API-Key-ID|x-api-key)["']?\s*[:=]\s*["'][A-Za-z\d_.+/=-]{20,}["'])""", re.I)
CLI = ["npx", "--yes", "skills@1.10.1"]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check_code(path, body):
    for lang, code in FENCE.findall(body):
        if lang == "python":
            ast.parse(code, filename=str(path))
        elif lang == "json":
            json.loads(code)
        elif lang in {"bash", "javascript"}:
            cmd = ["bash", "-n"] if lang == "bash" else ["node", "--input-type=module", "--check"]
            subprocess.run(cmd, input=code, text=True, check=True)


def check_tree():
    dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    names = []
    for p in dirs:
        errors = validate(p)
        require(not errors, f"{p}: {errors}")
        props = read_properties(p)
        require(props.license == "Apache-2.0" and props.metadata and props.metadata.get("internal") != "true"
                and all(isinstance(v, str) for v in props.metadata.values()), f"Invalid public metadata in {p}")
        names.append(props.name)
    require(len(names) == len(set(names)), "Duplicate skill name")
    catalog = re.findall(r"\[([a-z0-9-]+)\]\(skills/\1/SKILL\.md\)", (ROOT / "README.md").read_text())
    require(Counter(catalog) == Counter(names), "README catalog differs from installable directories")
    tracked = subprocess.check_output(["git", "-C", ROOT, "ls-files", "-z", "--cached", "--others",
                                       "--exclude-standard"]).decode().split("\0")
    files = [ROOT / x for x in tracked if x and (ROOT / x).is_file()]
    referenced, sources = set(), set()
    for p in files:
        data = p.read_bytes()
        if b"\x00" in data:
            continue
        body = data.decode()
        require(not TOKEN.search(body), f"Possible credential in {p.relative_to(ROOT)}")
        if p.suffix != ".md":
            continue
        owner = SKILLS / p.relative_to(SKILLS).parts[0] if p.is_relative_to(SKILLS) else None
        if owner:
            check_code(p, body)
            if p.name == "SKILL.md":
                require(len(body.splitlines()) < 500 and DOCS in body, f"Missing source or oversized {p}")
                require("Work in progress." not in body, f"Placeholder {p}")
        prose = FENCE.sub("", body)
        require("](" not in LINK.sub("", prose), f"Unclosed Markdown destination in {p}")
        for target in LINK.findall(prose):
            url, _ = urldefrag(target)
            if not url:
                continue
            parts = urlsplit(url)
            if parts.scheme:
                require(parts.scheme == "https" and parts.netloc and not re.search(r"\s", url),
                        f"Malformed or insecure link in {p}: {target}")
                if url.startswith(DOCS) and owner:
                    sources.add(url)
            else:
                dest = (p.parent / url).resolve()
                require(dest.exists() and dest.is_relative_to(owner or ROOT), f"Broken/nonportable link in {p}: {target}")
                referenced.add(dest)
    refs = {p for p in SKILLS.glob("*/references/**/*") if p.is_file()}
    require(not (refs - referenced), f"Unlinked references: {refs - referenced}")
    require(set(SKILLS.rglob("SKILL.md")) == {p / "SKILL.md" for p in dirs}, "Unexpected nested skills")
    manifest = {url: digest for digest, url in (line.split() for line in SNAPSHOT.read_text().splitlines())}
    require(sources <= set(manifest), f"Missing reviewed source hashes: {sorted(sources - set(manifest))}")
    print(f"{len(names)} valid skills, {len(refs)} linked reference files, {len(sources)} linked Gnani sources")
    return dirs, manifest


def check_freshness(manifest):
    def check(item):
        url, expected = item
        with urlopen(url, timeout=25) as response:
            digest = hashlib.sha256(response.read()).hexdigest()
        return url if digest != expected else None
    with ThreadPoolExecutor(max_workers=6) as pool:
        changed = [url for url in pool.map(check, manifest.items()) if url]
    require(not changed, "Review changed sources before updating the snapshot:\n" + "\n".join(changed))
    print(f"{len(manifest)} reviewed upstream files match the snapshot")


def check_install(dirs):
    names = {d.name for d in dirs}
    env = dict(os.environ, DISABLE_TELEMETRY="1", NO_COLOR="1", CI="1")
    def cli(cwd, *args):
        return subprocess.check_output([*CLI, *args], cwd=cwd, env=env, text=True, timeout=180)
    def contents(folder):
        return {str(f.relative_to(folder)): f.read_bytes() for f in folder.rglob("*") if f.is_file()}
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        source = base / "source"
        shutil.copytree(SKILLS, source / "skills")
        listing = cli(source, "add", ".", "--list")
        listed = re.findall(r"^│\s+([a-z0-9]+(?:-[a-z0-9]+)*)\s*$", listing, re.M)
        require(Counter(listed) == Counter(names), f"Unexpected CLI discovery: {listed}")
        agents = ["codex", "claude-code", "cursor", "windsurf", "github-copilot", "gemini-cli", "cline"]
        for selection in ["speech-to-text", "*"]:
            consumer = base / ("single" if selection != "*" else "all")
            consumer.mkdir()
            args = [a for agent in agents for a in ("--agent", agent)]
            cli(consumer, "add", str(source), "--skill", selection, *args, "--copy", "--yes")
            moved = source.rename(base / "source-offline")
            expected = {selection} if selection != "*" else names
            for agent in agents:
                rows = json.loads(cli(consumer, "list", "--agent", agent, "--json"))
                project = [r for r in rows if r["scope"] == "project"]
                require(Counter(r["name"] for r in project) == Counter(expected), f"{agent} catalog differs")
                for row in project:
                    p = Path(row["path"]).resolve()
                    require(p.is_relative_to(consumer) and contents(p) == contents(SKILLS / row["name"]),
                            f"{agent}: missing or changed files in {p}")
            require(not any(p.is_symlink() and not p.exists() for p in consumer.rglob("*")), "Broken install symlink")
            moved.rename(source)
            print(f"Installed {len(expected)} skill(s), verified copied files for {len(agents)} agents")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true", help="test Skills CLI discovery and isolated consumers")
    parser.add_argument("--sources", action="store_true", help="compare live Gnani docs to the reviewed hashes")
    args = parser.parse_args()
    directories, snapshot = check_tree()
    if args.install:
        check_install(directories)
    if args.sources:
        check_freshness(snapshot)
