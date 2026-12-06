#!/usr/bin/env python3
"""Validate source structure and exclusions without reading credentials or hardware."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent


def git(*args, input_text=None):
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], input=input_text,
        text=True, capture_output=True, check=True,
    ).stdout


def main():
    if Path(git("rev-parse", "--show-toplevel").strip()).resolve() != ROOT:
        raise ValueError("Initialize this child repository first")
    errors = []
    visible = set(filter(None, git(
        "ls-files", "--cached", "--others", "--exclude-standard", "-z"
    ).split("\0")))
    required = {
        "README.md", "AGENTS.md", ".gitignore", ".gitattributes", "Makefile",
        "config/sdr.env.example", "docs/handoff.md", "docs/requirements.md",
        "docs/roadmap.md", "docs/references.md", "docs/reference-manifest.json",
        "docs/integration.md", "docs/decisions/0001-project-scope.md",
        "docs/operations/README.md", "docs/testing/README.md", "web/README.md",
        "services/README.md", "deployment/README.md", "tests/README.md",
        "Website-Pictures/README.md", "DOCUMENTS/README.md",
        "scripts/commit-ai.sh", "scripts/sync.sh", "scripts/check.py",
    }
    errors.extend(f"Missing or ignored source: {p}" for p in sorted(required - visible))
    private = [
        "GLOBAL.env", "GLOBAL.env.backup", ".env", ".env.production",
        "config/private.env", "local/access.txt", "secrets/token", "certs/server.key",
        "data/decoder.json", "logs/server.log", "backups/state.tar", "tmp/work",
        "DOCUMENTS/manual.pdf", "captures/samples.bin", "recordings/audio.wav",
        "sample.iq", ".DS_Store", "node_modules/package/index.js",
    ]
    result = subprocess.run(
        ["git", "-C", str(ROOT), "check-ignore", "--no-index", "--stdin"],
        input="\n".join(private) + "\n", text=True, capture_output=True,
    )
    if result.returncode not in (0, 1):
        raise ValueError("Unable to check exclusions")
    ignored = set(result.stdout.splitlines())
    errors.extend(f"Private path is not ignored: {p}" for p in private if p not in ignored)
    tracked_ignored = git("ls-files", "--cached", "--ignored", "--exclude-standard", "-z")
    errors.extend(f"Ignored path is tracked: {p}" for p in tracked_ignored.split("\0") if p)

    for relative in sorted(visible):
        path = ROOT / relative
        if path.suffix == ".json":
            json.loads(path.read_text())
        if path.suffix != ".md":
            continue
        for target in re.findall(r"\[[^\]]*\]\(([^\n)]+)\)", path.read_text()):
            target = target.strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            if not (path.parent / unquote(parsed.path)).exists():
                errors.append(f"Broken local link in {relative}: {target}")

    manifest = json.loads((ROOT / "docs/reference-manifest.json").read_text())
    if manifest.get("manifest_version") != 1:
        errors.append("Unsupported reference manifest version")
    verified = 0
    optional_missing = 0
    for item in manifest["files"]:
        relative = item["path"]
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT):
            errors.append("Reference path escapes repository")
            continue
        if not path.is_file() and not item["tracked"]:
            optional_missing += 1
            continue
        if not path.is_file():
            errors.append(f"Missing reference: {relative}")
            continue
        content = path.read_bytes()
        if len(content) != item["bytes"] or hashlib.sha256(content).hexdigest() != item["sha256"]:
            errors.append(f"Reference changed: {relative}")
        if item["tracked"] and relative not in visible:
            errors.append(f"Reference is ignored: {relative}")
        verified += 1
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"OK: scaffold, JSON, local links, exclusions; {verified} reference hashes verified.")
    print(f"Optional local manuals absent: {optional_missing}.")
    print("No hardware, deployment, browser test or comprehensive secret scan performed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"Check could not complete: {type(exc).__name__}", file=sys.stderr)
        sys.exit(1)
