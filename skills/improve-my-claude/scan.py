#!/usr/bin/env python3
"""Summarise recent Claude Code sessions for the improve-my-claude skill.

Usage: python3 scan.py [--days 7] [--selftest]
Prints compact markdown. Secret values are never printed, only where they appeared.
"""
import collections, glob, json, os, re, sys, time

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|xox[abpr]-[\w-]{10,}"
    r"|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|spt_[\w-]{16,}"
    r"|\b\w*(?:TOKEN|SECRET|PASSWORD|API_?KEY)\w*=\S{8,})", re.I)
ERROR = re.compile(r"^\s*(?:\w+)?Error:?\s.{0,80}|\b(EADDRINUSE|ECONNREFUSED|EACCES|ENOENT|MODULE_NOT_FOUND)\b", re.M)


def secret_kind(m):
    s = m.group(0)
    return s.split("=")[0] + "=…" if "=" in s else s[:4] + "…"


def text_of(j):
    c = j.get("message", {}).get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def scan(days):
    since = time.time() - days * 86400
    since_iso = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(since))
    root = os.path.expanduser("~/.claude/projects")
    sessions, prompts, secrets = [], [], []
    errors = collections.defaultdict(set)
    for f in glob.glob(os.path.join(root, "*", "*.jsonl")):
        if os.path.getmtime(f) < since:
            continue
        cwd, turns, comps, interrupts, out_tok, cache_tok, start, end = None, 0, 0, 0, 0, 0, None, ""
        for line in open(f, errors="ignore"):
            try:
                j = json.loads(line)
            except ValueError:
                continue
            cwd = cwd or j.get("cwd")
            start = start or j.get("timestamp")
            end = j.get("timestamp") or end
            if j.get("isCompactSummary"):
                comps += 1
                continue
            if j.get("type") == "assistant":
                u = j.get("message", {}).get("usage", {}) or {}
                out_tok += u.get("output_tokens", 0)
                cache_tok += u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
            if j.get("type") != "user" or j.get("isMeta") or j.get("toolUseResult"):
                continue
            t = text_of(j).strip()
            if not t or t.startswith(("<command", "<local-command", "<system-reminder")) or t.startswith("This session is being continued"):
                continue
            if t.startswith("[Request interrupted"):
                interrupts += 1
                continue
            turns += 1
            proj = os.path.basename(cwd or "?")
            for m in SECRET.finditer(t):
                secrets.append(f"{proj} {(j.get('timestamp') or '')[:10]}: {secret_kind(m)}")
            for m in ERROR.finditer(t):
                errors[m.group(0).strip()[:90]].add(proj)
            short = SECRET.sub("[REDACTED]", re.sub(r"\s+", " ", t))
            prompts.append(f"- {proj}: [{len(t)}] {short[:220]}")
        if turns and end >= since_iso:
            sessions.append((cwd or "?", turns, comps, interrupts, os.path.getsize(f) // 1024, out_tok, cache_tok, (start or "")[:10]))

    out = [f"# Claude sessions, last {days} days", "", "## Sessions (biggest token use first)",
           "| project | started | turns | compactions | interrupts | size KB | output tok | cache tok | CLAUDE.md |", "|---|---|---|---|---|---|---|---|---|"]
    for s in sorted(sessions, key=lambda s: -s[6]):
        has = "yes" if os.path.isfile(os.path.join(s[0], "CLAUDE.md")) else "NO"
        out.append(f"| {os.path.basename(s[0])} | {s[7]} | {s[1]} | {s[2]} | {s[3]} | {s[4]} | {s[5]:,} | {s[6]:,} | {has} |")
    out += ["", "## Possible secrets pasted (values hidden)"] + (sorted(set(secrets)) or ["none"])
    rep = [f"- ({len(p)} projects: {', '.join(sorted(p))}) {e}" for e, p in errors.items() if len(p) > 1]
    out += ["", "## Errors pasted in more than one project"] + (rep or ["none"])
    out += ["", f"## User prompts ({len(prompts)}, newest files last, capped at 300)"] + prompts[-300:]
    return "\n".join(out)


def selftest():
    t = "SP_TOKEN=spt_EXAMPLEexampleEXAMPLE node collect.mjs ghp_" + "a" * 30
    assert "spt_EXAMPLE" not in SECRET.sub("[REDACTED]", t)
    assert [secret_kind(m) for m in SECRET.finditer(t)][0] == "SP_TOKEN=…"
    assert ERROR.search("Error: listen EADDRINUSE: address already in use")
    print("ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 7
        print(scan(days))
