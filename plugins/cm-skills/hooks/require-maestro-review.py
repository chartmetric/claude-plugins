#!/usr/bin/env python3
"""PreToolUse guard: PR reviews/approvals/merges must go through the Maestro
`chartmetric-claude` GitHub App, never the caller's personal `gh` identity.

`gh pr review` / `gh pr merge` (and the equivalent raw REST calls) authenticate
as whoever is logged into `gh` locally, so a review posted that way lands under
an individual's account. Chartmetric requires these to be posted by the
`chartmetric-claude` App (write-capable, allowlisted, audited). This hook blocks
the personal-identity commands and points Claude at the Maestro MCP tools.

Only repos owned by the `chartmetric` GitHub org are gated. A command can name
several repos, so the hook collects every owner it could target: `-R`/`--repo`,
`GH_REPO`, GitHub URLs, `repos/OWNER/...` API paths, and the git remotes of the
starting folder and of each folder the command `cd`s into. It blocks if any owner
is `chartmetric`, if one of these can't be resolved, or if there are none. This
sometimes blocks a personal repo, such as `-R someone/blog` run from a chartmetric
clone.

Blocking mechanism: exit code 2 on PreToolUse blocks the tool call and feeds
stderr back to Claude. Any other command exits 0 (allow) — read-only
`gh` calls (`gh pr view`, `gh pr diff`, `gh search`, …) are never touched.
"""

import json
import os
import re
import shlex
import subprocess
import sys

_GATED_OWNER = "chartmetric"
# Stands in for the owner when a command names a target we can't resolve.
_UNKNOWN = "?"

# `gh pr review` / `gh pr merge` are always writes — no read-only variant exists.
_GH_PR_WRITE = re.compile(r"\bgh\s+pr\s+(?:review|merge)\b")

# The raw REST review/merge endpoints. Reading these (GET) is allowed; only a
# mutation must go through Maestro, so `gh api` calls are gated on method below.
_GH_API = re.compile(r"\bgh\s+api\b")
_REVIEW_MERGE_ENDPOINT = re.compile(r"/pulls/\d+/(?:reviews|merge)\b")

# `gh api` defaults to GET, but any body field flips the default to POST; -X/--method
# sets it explicitly. A call is a write unless it's an explicit GET with no body.
_EXPLICIT_GET = re.compile(r"(?:-X|--method)[=\s]+GET\b", re.IGNORECASE)
_WRITE_METHOD = re.compile(r"(?:-X|--method)[=\s]+(?:POST|PUT|PATCH|DELETE)\b", re.IGNORECASE)
_BODY_FLAG = re.compile(r"(?:^|\s)(?:-f|-F|--field|--raw-field|--input)\b")

_REPO_VALUE = re.compile(r"(?:(?:^|\s)(?:-R|--repo)[=\s]*|\bGH_REPO=)[\"']?([^\s;&|)\"']+)")
_GITHUB_URL = re.compile(r"github\.com[/:]([\w.-]+)/[\w.-]+")
_API_REPO_PATH = re.compile(r"\brepos/([^\s/\"']+)/[^\s/\"']+/pulls/")
# Any host counts, because an SSH alias for github.com can have any name.
_REMOTE_URL = re.compile(r":(?:.*/)?([\w.-]+)/[\w.-]+/?$")
_CD = re.compile(
    r"(?:^|[;&|({\n`]|\b(?:then|do|else)\s)\s*(?:cd|pushd)[ \t]+"
    r"((?:\"(?:\\.|[^\"\\])*\"|'[^']*'|\\.|[^\s;&|)\"'\\])+)",
    re.DOTALL,
)


def _named_owners(command: str) -> set[str]:
    owners = set(_GITHUB_URL.findall(command))
    for repo in [*_REPO_VALUE.findall(command), os.environ.get("GH_REPO", "")]:
        if "$" in repo or "`" in repo:
            owners.add(_UNKNOWN)
        elif "/" in repo:
            owners.add(repo.split("/")[-2])
    for owner in _API_REPO_PATH.findall(command):
        if "$" in owner or "`" in owner:
            owners.add(_UNKNOWN)
        elif owner != "{owner}":
            owners.add(owner)
    return owners


def _remote_owners(directory: str) -> set[str]:
    try:
        out = subprocess.run(
            ["git", "-C", directory, "remote", "-v"],
            capture_output=True, text=True, timeout=5,
        ).stdout
    except Exception:
        return {_UNKNOWN}
    urls = [line.split("\t")[1].rsplit(" (", 1)[0] for line in out.splitlines()]
    owners = {m.group(1) for url in urls if (m := _REMOTE_URL.search(url))}
    return owners or ({_UNKNOWN} if urls else set())


def _folder_owners(command: str, cwd: str) -> set[str]:
    dirs = {cwd}
    owners = set()
    for word in _CD.findall(command):
        target = re.sub(r"^\$(?:HOME\b|\{HOME\})", "~", "".join(shlex.split(word)))
        # A `cd` may follow an earlier one or undo it, so try it from every folder so far.
        entered = {os.path.realpath(os.path.join(d, os.path.expanduser(target))) for d in dirs}
        entered = {d for d in entered if os.path.isdir(d)}
        if not entered:
            owners.add(_UNKNOWN)
        dirs |= entered
    return owners.union(*map(_remote_owners, dirs))


def _may_target_chartmetric(command: str, cwd: str) -> bool:
    owners = {o.lower() for o in _named_owners(command) | _folder_owners(command, cwd)}
    return not owners or bool(owners & {_GATED_OWNER, _UNKNOWN})


def _is_review_or_merge_write(command: str) -> bool:
    if _GH_PR_WRITE.search(command):
        return True
    if _GH_API.search(command) and _REVIEW_MERGE_ENDPOINT.search(command):
        if _EXPLICIT_GET.search(command):
            return False
        return bool(_WRITE_METHOD.search(command) or _BODY_FLAG.search(command))
    return False

_MESSAGE = (
    "BLOCKED by cm-skills: this posts a PR review/approval/merge as your PERSONAL "
    "GitHub account.\n"
    "Chartmetric requires PR reviews, approvals, and merges to be posted by the "
    "`chartmetric-claude` GitHub App (write-capable, allowlisted, audited) — never "
    "an individual's `gh` login.\n\n"
    "Use the Maestro MCP tools instead (they authenticate as the App via a "
    "short-lived installation token):\n"
    '  - submit_pr_review(owner, repo, number, event="APPROVE"|"REQUEST_CHANGES"|'
    '"COMMENT", body=...)\n'
    "  - approve_pull_request(owner, repo, number, body=...)\n\n"
    "If the Maestro MCP server is not connected, connect it (employee Google "
    "sign-in) and retry. Do NOT fall back to `gh pr review`/`gh pr merge`.\n\n"
    "Only chartmetric-org repos are gated. If this PR is in another org's repo, run "
    "the command from a clone of that repo, with literal paths and repo names."
)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        # Can't parse the hook payload — fail open so we never wedge Bash.
        return 0

    command = ((payload.get("tool_input") or {}).get("command")) or ""
    cwd = payload.get("cwd") or os.getcwd()
    if _is_review_or_merge_write(command) and _may_target_chartmetric(command, cwd):
        sys.stderr.write(_MESSAGE)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
