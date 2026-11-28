#!/usr/bin/env python3
"""dsh_digest.py — enumerate and digest DeepSeek Harness (DSH) conversation logs.

DSH stores every conversation as ~/.dsh/sessions/<cwd-slug>/session-<uuid>/session.v4.jsonl.zstd.
This tool extracts the human-readable parts (user texts, assistant replies, session title)
so a recurring agent task can review what was learned and reconcile it with the Obsidian vault.

Usage:
  dsh_digest.py list [--json]                     # one line (or JSON entry) per session
  dsh_digest.py digest <id-prefix> [options]      # readable digest of one conversation
  dsh_digest.py digest <id-prefix> --out FILE     # write digest to FILE instead of stdout

Digest options:
  --max-chars N   truncate the conversation text to N chars (head+tail kept). Default 40000; 0 = full.
  --reasoning     also include assistant reasoning blocks (noisy, off by default).
  --tools         also include tool-call names/args one-liners (off by default).
"""
import argparse
import glob
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

SESSIONS_GLOB = os.path.expanduser("~/.dsh/sessions/*/session-*")


def _decompress_lines(path):
    p = subprocess.Popen(["zstd", "-dc", path], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True)
    try:
        for line in p.stdout:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue
    finally:
        p.wait()


def _session_file(dirpath):
    for name in ("session.v4.jsonl.zstd",):
        f = os.path.join(dirpath, name)
        if os.path.exists(f):
            return f
    return None


def _iso(ms):
    if not ms:
        return "?"
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def _scan(dirpath):
    """Return (header, title, user_count, asst_count) for one session dir."""
    sf = _session_file(dirpath)
    if not sf:
        return None
    header, title = None, None
    user_n = asst_n = 0
    for o in _decompress_lines(sf):
        t = o.get("type")
        if t == "session":
            header = o
        elif t == "session/title":
            title = (o.get("data") or {}).get("title") or title
        elif t == "user/message":
            d = o.get("data") or {}
            if (d.get("source") or {}).get("kind") == "user":
                user_n += 1
        elif t == "assistant/message":
            asst_n += 1
    header = header or {}
    return {"id": header.get("id") or os.path.basename(dirpath),
            "dir": dirpath, "file": sf, "cwd": header.get("cwd", "?"),
            "created": _iso(header.get("createdAt")),
            "mtime": datetime.fromtimestamp(os.path.getmtime(sf),
                                            tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "bytes": os.path.getsize(sf),
            "title": title, "user_msgs": user_n, "assistant_msgs": asst_n}


def cmd_list(args):
    rows = []
    for d in sorted(glob.glob(SESSIONS_GLOB)):
        info = _scan(d)
        if info:
            rows.append(info)
    if args.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            print(f"{r['id']}  {r['mtime']}  {r['bytes']:>9}  cwd={r['cwd']}  title={r['title']!r}  umsg={r['user_msgs']}")
    print(f"# {len(rows)} sessions", file=sys.stderr)


def _find(prefix):
    hits = [d for d in glob.glob(SESSIONS_GLOB)
            if os.path.basename(d) == prefix or os.path.basename(d).replace("session-", "") == prefix
            or os.path.basename(d).startswith(prefix if prefix.startswith("session-") else "session-" + prefix)]
    if not hits:
        sys.exit(f"no session matching {prefix!r}")
    if len(hits) > 1:
        sys.exit(f"ambiguous prefix {prefix!r}: {', '.join(os.path.basename(h) for h in hits)}")
    return hits[0]


def _blocks_text(content, want_reasoning=False, want_tools=False):
    out = []
    for b in content if isinstance(content, list) else []:
        if not isinstance(b, dict):
            continue
        bt = b.get("type")
        if bt == "text":
            out.append(b.get("text", ""))
        elif bt == "reasoning" and want_reasoning:
            out.append("[reasoning] " + b.get("text", ""))
        elif bt == "tool-call" and want_tools:
            out.append(f"[tool:{b.get('name')}] {str(b.get('arguments',''))[:200]}")
    return "\n".join(x for x in out if x)


def cmd_digest(args):
    d = _find(args.id_prefix)
    sf = _session_file(d)
    parts, header, title = [], None, None
    for o in _decompress_lines(sf):
        t = o.get("type")
        if t == "session":
            header = o
        elif t == "session/title":
            title = (o.get("data") or {}).get("title") or title
        elif t == "user/message":
            dd = o.get("data") or {}
            if (dd.get("source") or {}).get("kind") != "user":
                continue
            txt = _blocks_text(dd.get("content"), args.reasoning, args.tools)
            if txt.strip():
                parts.append("USER: " + txt)
        elif t == "assistant/message":
            msg = (o.get("data") or {}).get("message") or {}
            txt = _blocks_text(msg.get("content"), args.reasoning, args.tools)
            if txt.strip():
                parts.append("ASSISTANT: " + txt)
    header = header or {}
    head = (f"# Session {header.get('id','?')}\n"
            f"title: {title}\ncwd: {header.get('cwd','?')}\n"
            f"created: {_iso(header.get('createdAt'))}  updated: "
            f"{datetime.fromtimestamp(os.path.getmtime(sf), tz=timezone.utc).strftime('%Y-%m-%d %H:%M')}\n"
            f"source file: {sf}\n\n")
    body = "\n\n".join(parts)
    if args.max_chars and len(body) > args.max_chars:
        keep_head, keep_tail = int(args.max_chars * 0.6), int(args.max_chars * 0.4)
        body = (body[:keep_head]
                + f"\n\n[... {len(body)-keep_head-keep_tail} chars snipped; rerun with --max-chars 0 or --out for full text ...]\n\n"
                + body[-keep_tail:])
    text = head + body + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote {len(text)} chars to {args.out}")
    else:
        print(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    lp = sub.add_parser("list")
    lp.add_argument("--json", action="store_true")
    lp.set_defaults(func=cmd_list)
    dp = sub.add_parser("digest")
    dp.add_argument("id_prefix", help="session id or unique prefix")
    dp.add_argument("--max-chars", type=int, default=40000)
    dp.add_argument("--reasoning", action="store_true")
    dp.add_argument("--tools", action="store_true")
    dp.add_argument("--out", help="write digest to this file instead of stdout")
    dp.set_defaults(func=cmd_digest)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
