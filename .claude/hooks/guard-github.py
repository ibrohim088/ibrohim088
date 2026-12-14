#!/usr/bin/env python3
"""Claude Code PreToolUse hook that blocks unapproved GitHub clones/downloads
and routes all external GitHub access through scripts/github-fetch.py.
"""

from __future__ import annotations

import json
import re
import sys

GITHUB_HOSTS_RE = re.compile(
    r"(github\.com|raw\.githubusercontent\.com|api\.github\.com|codeload\.github\.com)",
    re.IGNORECASE,
)
CLONE_OR_ARCHIVE_RE = re.compile(
    r"\b(git\s+clone|gh\s+repo\s+clone|gh\s+api|degit)\b",
    re.IGNORECASE,
)
NET_TOOL_RE = re.compile(
    r"\b(curl|wget|iwr|irm|Invoke-WebRequest|Invoke-RestMethod|Start-BitsTransfer|urllib|requests\.get)\b",
    re.IGNORECASE,
)


def decision(kind: str, reason: str) -> dict:
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": kind,
            "permissionDecisionReason": reason,
        }
    }


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        print(
            json.dumps(
                decision(
                    "deny",
                    "Guard hook could not parse tool input; blocking as a precaution.",
                )
            )
        )
        return 0

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}

    if tool_name == "WebFetch":
        url = str(tool_input.get("url", ""))
        if GITHUB_HOSTS_RE.search(url):
            print(
                json.dumps(
                    decision(
                        "deny",
                        "Direct WebFetch to GitHub is blocked. Use `python scripts/github-fetch.py inspect` or `read`.",
                    )
                )
            )
        return 0

    if tool_name != "Bash":
        return 0

    cmd = str(tool_input.get("command", ""))

    # Always block direct clone/download commands, even if chained with github-fetch.py.
    if CLONE_OR_ARCHIVE_RE.search(cmd):
        print(
            json.dumps(
                decision(
                    "deny",
                    "Cloning or downloading repositories directly is blocked. Use `python scripts/github-fetch.py`.",
                )
            )
        )
        return 0

    if GITHUB_HOSTS_RE.search(cmd) and NET_TOOL_RE.search(cmd):
        print(
            json.dumps(
                decision(
                    "deny",
                    "Direct GitHub HTTP download is blocked. Use `python scripts/github-fetch.py inspect/read/fetch`.",
                )
            )
        )
        return 0

    # Allow standalone github-fetch.py invocations (no shell chaining),
    # and require UI confirmation on `fetch --approved`.
    if re.match(
        r"^\s*(python3?|py)\s+[^\s;|&`]*github-fetch\.py\b",
        cmd,
        re.IGNORECASE,
    ) and not re.search(r"[;&|`$()<>]", cmd):
        if re.search(r"\bfetch\b", cmd) and "--approved" in cmd:
            print(
                json.dumps(
                    decision(
                        "ask",
                        "Confirm writing this external GitHub file into the workspace.",
                    )
                )
            )
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
