#!/usr/bin/env python3
"""Controlled GitHub inspection and single-file fetch utility.

Prevents silent whole-repository downloads by separating read-only inspection
(`inspect`, `read`) from gated single-file imports (`fetch --approved`).
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_BASE = "https://api.github.com"
RAW_BASE = "https://raw.githubusercontent.com"
MAX_FILE_BYTES = 512 * 1024  # 512 KB safety cap per fetched file
PROTECTED_PREFIXES = (".git", ".claude", "scripts/github-fetch.py")


def parse_repo_ref(raw: str) -> tuple[str, str, str | None, str | None]:
    """Parse owner/repo or GitHub URL into (owner, repo, ref, sub_path)."""
    raw = raw.strip().rstrip("/")
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", raw):
        owner, repo = raw.split("/", 1)
        return owner, repo.removesuffix(".git"), None, None

    parsed = urllib.parse.urlparse(raw)
    if parsed.netloc not in ("github.com", "www.github.com"):
        raise ValueError(f"Unsupported host in '{raw}'. Expected github.com or owner/repo.")

    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 2:
        raise ValueError(f"Cannot extract owner/repo from '{raw}'.")

    owner = parts[0]
    repo = parts[1].removesuffix(".git")
    ref = None
    sub_path = None
    if len(parts) >= 4 and parts[2] in ("tree", "blob"):
        ref = parts[3]
        if len(parts) > 4:
            sub_path = "/".join(parts[4:])
    return owner, repo, ref, sub_path


def github_request(url: str, accept: str = "application/vnd.github+json") -> bytes:
    """Perform a GET request to GitHub with optional GITHUB_TOKEN auth."""
    headers = {
        "User-Agent": "ibrohim088-github-fetch/1.0",
        "Accept": accept,
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub HTTP {exc.code} for {url}: {body[:300]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error for {url}: {exc.reason}") from exc


def get_repo_info(owner: str, repo: str) -> dict:
    data = github_request(f"{API_BASE}/repos/{owner}/{repo}")
    return json.loads(data.decode("utf-8"))


def get_contents(owner: str, repo: str, path: str, ref: str) -> dict | list:
    encoded_path = urllib.parse.quote(path.lstrip("/"), safe="/")
    url = f"{API_BASE}/repos/{owner}/{repo}/contents/{encoded_path}?ref={urllib.parse.quote(ref)}"
    data = github_request(url)
    return json.loads(data.decode("utf-8"))


def cmd_inspect(args: argparse.Namespace) -> int:
    owner, repo, url_ref, url_path = parse_repo_ref(args.repo)
    info = get_repo_info(owner, repo)
    ref = args.ref or url_ref or info.get("default_branch", "main")
    sub_path = (args.path or url_path or "").strip("/")

    license_info = (info.get("license") or {}).get("spdx_id") or "NONE"
    print(f"Repo:        {info.get('full_name')}")
    print(f"Description: {info.get('description') or '(none)'}")
    print(f"Branch/Ref:  {ref} (default: {info.get('default_branch')})")
    print(f"License:     {license_info}")
    print(f"Stars:       {info.get('stargazers_count', 0)}")
    print("-" * 60)

    if sub_path:
        entries = get_contents(owner, repo, sub_path, ref)
        if isinstance(entries, dict):
            print(f"[file] {entries.get('path')} ({entries.get('size', 0)} bytes)")
            return 0
        for item in entries[: args.limit]:
            kind = "dir " if item.get("type") == "dir" else "file"
            size = f" ({item.get('size', 0)} B)" if kind == "file" else ""
            print(f"[{kind}] {item.get('path')}{size}")
        if len(entries) > args.limit:
            print(f"... truncated ({len(entries) - args.limit} more entries)")
        return 0

    tree_url = f"{API_BASE}/repos/{owner}/{repo}/git/trees/{urllib.parse.quote(ref)}?recursive=1"
    tree_data = json.loads(github_request(tree_url).decode("utf-8"))
    items = tree_data.get("tree", [])
    for item in items[: args.limit]:
        kind = "dir " if item.get("type") == "tree" else "file"
        size = f" ({item.get('size', 0)} B)" if item.get("size") is not None else ""
        print(f"[{kind}] {item.get('path')}{size}")
    if len(items) > args.limit or tree_data.get("truncated"):
        print(f"... truncated (showing {min(len(items), args.limit)} of {len(items)} entries)")
    return 0


def decode_file_payload(payload: dict, owner: str, repo: str, file_path: str, ref: str) -> bytes:
    if payload.get("encoding") == "base64" and payload.get("content"):
        return base64.b64decode(payload["content"])
    download_url = payload.get("download_url") or (
        f"{RAW_BASE}/{owner}/{repo}/{urllib.parse.quote(ref)}/{urllib.parse.quote(file_path.lstrip('/'))}"
    )
    return github_request(download_url, accept="application/octet-stream")


def cmd_read(args: argparse.Namespace) -> int:
    owner, repo, url_ref, url_path = parse_repo_ref(args.repo)
    file_path = (args.file_path or url_path or "").lstrip("/")
    if not file_path:
        raise ValueError("A file path is required for 'read'.")

    ref = args.ref or url_ref or get_repo_info(owner, repo).get("default_branch", "main")
    payload = get_contents(owner, repo, file_path, ref)
    if isinstance(payload, list):
        raise ValueError(f"'{file_path}' is a directory. Use 'inspect --path {file_path}' instead.")

    raw_bytes = decode_file_payload(payload, owner, repo, file_path, ref)
    text = raw_bytes.decode("utf-8", errors="replace")
    lines = text.splitlines()

    start, end = 1, len(lines)
    if args.lines:
        match = re.fullmatch(r"(\d+)-(\d+)", args.lines.strip())
        if not match:
            raise ValueError("--lines must be formatted as START-END, e.g. 1-120")
        start = max(1, int(match.group(1)))
        end = min(len(lines), int(match.group(2)))

    print(f"# {owner}/{repo}@{ref}:{file_path} (lines {start}-{end} of {len(lines)})")
    for idx in range(start, end + 1):
        print(f"{idx:>5}: {lines[idx - 1]}")
    return 0


def resolve_safe_dest(dest_arg: str) -> tuple[Path, Path]:
    repo_root = Path(__file__).resolve().parents[1]
    dest = (repo_root / dest_arg).resolve()
    try:
        rel = dest.relative_to(repo_root)
    except ValueError as exc:
        raise ValueError(f"Destination '{dest}' escapes workspace '{repo_root}'.") from exc

    rel_posix = rel.as_posix()
    for prefix in PROTECTED_PREFIXES:
        if rel_posix == prefix or rel_posix.startswith(prefix.rstrip("/") + "/"):
            raise ValueError(f"Refusing to write into protected path '{rel_posix}'.")
    return repo_root, dest


def append_audit_log(repo_root: Path, entry: dict) -> None:
    log_path = repo_root / ".claude" / "github-imports.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def cmd_fetch(args: argparse.Namespace) -> int:
    owner, repo, url_ref, url_path = parse_repo_ref(args.repo)
    file_path = (args.file_path or url_path or "").lstrip("/")
    if not file_path:
        raise ValueError("A single file path is required. Whole-repository downloads are blocked.")

    info = get_repo_info(owner, repo)
    ref = args.ref or url_ref or info.get("default_branch", "main")
    license_id = (info.get("license") or {}).get("spdx_id") or "NONE"

    payload = get_contents(owner, repo, file_path, ref)
    if isinstance(payload, list):
        raise ValueError(
            f"'{file_path}' is a directory. Whole-directory/repo pulls are blocked; fetch only specific files."
        )

    size = int(payload.get("size") or 0)
    if size > MAX_FILE_BYTES and not args.force:
        raise ValueError(
            f"File size ({size} bytes) exceeds {MAX_FILE_BYTES} bytes limit. Pass --force if explicitly approved."
        )

    repo_root, dest = resolve_safe_dest(args.dest)
    rel_dest = dest.relative_to(repo_root).as_posix()

    if not args.approved:
        print("[PLAN - NO FILES WRITTEN]")
        print(f"  Source:  https://github.com/{owner}/{repo}/blob/{ref}/{file_path}")
        print(f"  License: {license_id}")
        print(f"  Size:    {size} bytes")
        print(f"  Dest:    {rel_dest}")
        print("Approval required: show this plan to the user and re-run with --approved after confirmation.")
        return 2

    raw_bytes = decode_file_payload(payload, owner, repo, file_path, ref)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw_bytes)

    append_audit_log(
        repo_root,
        {
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "repo": f"{owner}/{repo}",
            "ref": ref,
            "source_path": file_path,
            "dest_path": rel_dest,
            "bytes": len(raw_bytes),
            "license": license_id,
        },
    )
    print(f"Fetched {owner}/{repo}@{ref}:{file_path} -> {rel_dest} ({len(raw_bytes)} bytes)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Controlled GitHub inspect/read/fetch tool (blocks silent full-repo pulls)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect", help="List repo metadata and file tree (read-only)")
    p_inspect.add_argument("repo", help="owner/repo or GitHub URL")
    p_inspect.add_argument("--ref", help="Branch, tag, or commit SHA")
    p_inspect.add_argument("--path", help="Subdirectory path to list")
    p_inspect.add_argument("--limit", type=int, default=60, help="Max entries to display")

    p_read = sub.add_parser("read", help="Print a single remote file to stdout (read-only)")
    p_read.add_argument("repo", help="owner/repo or GitHub URL")
    p_read.add_argument("file_path", nargs="?", help="Path to file in repository")
    p_read.add_argument("--ref", help="Branch, tag, or commit SHA")
    p_read.add_argument("--lines", help="Line range START-END, e.g. 1-120")

    p_fetch = sub.add_parser("fetch", help="Fetch a single file to --dest (requires --approved)")
    p_fetch.add_argument("repo", help="owner/repo or GitHub URL")
    p_fetch.add_argument("file_path", nargs="?", help="Path to file in repository")
    p_fetch.add_argument("--dest", required=True, help="Relative destination path inside workspace")
    p_fetch.add_argument("--ref", help="Branch, tag, or commit SHA")
    p_fetch.add_argument("--approved", action="store_true", help="Confirm user approved this import")
    p_fetch.add_argument("--force", action="store_true", help="Allow files larger than 512 KB")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            return cmd_inspect(args)
        if args.command == "read":
            return cmd_read(args)
        if args.command == "fetch":
            return cmd_fetch(args)
        parser.print_help()
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
