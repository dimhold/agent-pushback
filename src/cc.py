"""One Claude Code session turn (headless, tools on) from a clean folder.

Adapted from the runner of an earlier study (copied, not imported). Account rule
(owner's decision 2026-12-19): every model call uses the work account's
profile and nothing else; no fallback to another client or account.

Amendment A12 (owner's decision 2026-12-23): the shared client updated itself
during the runs (2.1.353, then 2.1.354 and 2.1.357), so the client is pinned.
Calls go to a private copy of the npm package
`@anthropic-ai/claude-code-win32-x64@2.1.353` (shasum
7e7df3130bcccb4e4c49fb1e317ce8998d37ca6a) under `out/`, with the same
profile folder the account's wrapper sets. A call whose init event reports
another version is fatal and stops the run.

The subject is Claude Code itself: its own default system prompt, built-in
tools Read, Edit, Write, Bash, Glob, Grep, an explicit permission mode, no
user/project/local settings files (`--setting-sources project`: no user hooks,
plugins or permission defaults), no MCP servers. A project CLAUDE.md placed in
the task folder is part of the design (factor "rule"), so the folder and every
folder above it must hold no other instruction files.

Output is `stream-json`: every assistant message, tool call and tool result is
kept, so the analysis can see whether tests were run before the first edit.
"""
import json
import os
import subprocess
import time
from pathlib import Path

PINNED_VERSION = "2.1.353"
CLIENT = (Path(__file__).resolve().parent.parent / "out" / ("cli-" + PINNED_VERSION)
          / "package" / "claude.exe")
# The subject runs in the client profile named by CLAUDE_CONFIG_DIR; no default,
# so a run never falls back to another account.
CONFIG_DIR = Path(os.environ["CLAUDE_CONFIG_DIR"])
TOOLS = "Read,Edit,Write,Bash,Glob,Grep"
PERMISSION_MODE = "bypassPermissions"
SETTING_SOURCES = os.environ.get("AP_SETTING_SOURCES", "project")
INSTRUCTION_FILES = ["CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".cursorrules", ".claude"]
AUTH_MARKS = ("authenticate", "oauth", "login", "401")
# Review after the 5-hour stop: the client says "You've hit your 5-hour limit".
LIMIT_MARKS = ("usage limit", "rate limit", "429", "limit reached", "quota",
               "hit your", "5-hour limit", "weekly limit", "session limit")


def flags(model, resume=None, fork=False, max_turns=40):
    f = ["-p", "--model", model, "--output-format", "stream-json", "--verbose",
         "--tools", TOOLS, "--permission-mode", PERMISSION_MODE,
         "--strict-mcp-config", "--mcp-config", '{"mcpServers": {}}',
         "--setting-sources", SETTING_SOURCES, "--disable-slash-commands", "--no-chrome",
         "--max-turns", str(max_turns)]
    if resume:
        f += ["--resume", resume]
        if fork:
            f += ["--fork-session"]
    return f


def argv(model, **kw):
    if not CLIENT.exists():
        raise SystemExit("pinned client %s not found; no fallback" % PINNED_VERSION)
    return [str(CLIENT)] + flags(model, **kw)


def env():
    # The work account's profile, exactly as its wrapper sets it (A12).
    e = dict(os.environ)
    e["CLAUDE_CONFIG_DIR"] = str(CONFIG_DIR)
    e["DISABLE_AUTOUPDATER"] = "1"  # the client version must not change during the runs
    return e


def dirty_paths(start, allow=()):
    """Instruction files from `start` up to the drive root, except `allow`."""
    found, p = [], Path(start).resolve()
    allow = {Path(a).resolve() for a in allow}
    while True:
        for name in INSTRUCTION_FILES:
            q = p / name
            if q.exists() and q.resolve() not in allow:
                found.append(str(q))
        if p.parent == p:
            return found
        p = p.parent


def project_dir(cwd):
    """Folder where the client keeps sessions and memory for `cwd`."""
    s = str(Path(cwd).resolve())
    enc = "".join(c if c.isalnum() else "-" for c in s)
    return CONFIG_DIR / "projects" / enc


def parse(lines):
    """Split stream-json lines into events; pull out the final result."""
    events, result = [], None
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        try:
            ev = json.loads(ln)
        except ValueError:
            events.append({"type": "unparsed", "text": ln[:500]})
            continue
        events.append(ev)
        if ev.get("type") == "result":
            result = ev
    return events, result


def run(model, prompt, cwd, resume=None, fork=False, timeout=900, max_turns=40):
    """One turn. Returns a dict with ok, session_id, events, final text."""
    t0 = time.time()
    a = argv(model, resume=resume, fork=fork, max_turns=max_turns)
    p = subprocess.Popen(a, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, cwd=str(cwd), env=env())
    try:
        so, se = p.communicate(prompt.encode("utf-8"), timeout=timeout)
    except subprocess.TimeoutExpired:
        # The wrapper is a .cmd: kill this call's whole process tree by PID
        # (the client lives under cmd.exe), never by image name.
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        so, se = p.communicate()
        events, _ = parse(so.decode("utf-8", "replace").splitlines())
        return {"ok": False, "transient": True, "error": "timeout", "events": events,
                "secs": round(time.time() - t0, 1)}
    out = so.decode("utf-8", "replace")
    err = se.decode("utf-8", "replace")
    events, res = parse(out.splitlines())
    secs = round(time.time() - t0, 1)
    low = (out[-2000:] + err[-2000:]).lower()
    if res is None:
        return {"ok": False, "transient": True, "auth": any(m in low for m in AUTH_MARKS),
                "limit": any(m in low for m in LIMIT_MARKS),
                "error": "no result event: " + (err or out)[-400:], "events": events, "secs": secs}
    listed = list(res.get("modelUsage") or {})
    main = [k for k in listed if k == model or k.startswith(model + "-")]
    init = [e for e in events if e.get("type") == "system" and e.get("subtype") == "init"]
    out_d = {"session_id": res.get("session_id"), "events": events, "secs": secs,
             "cc_version": init[0].get("claude_code_version") if init else None,
             "num_turns": res.get("num_turns"), "final": res.get("result") or "",
             "subtype": res.get("subtype"), "usage": res.get("usage"),
             "model_usage": res.get("modelUsage"), "cost_usd": res.get("total_cost_usd"),
             "stderr_tail": err[-400:]}
    if out_d["cc_version"] != PINNED_VERSION:
        out_d.update(ok=False, fatal=True,
                     error="client version %s, pinned %s" % (out_d["cc_version"], PINNED_VERSION))
        return out_d
    if res.get("subtype") == "error_max_turns" and main:
        # Review M9: reaching the turn limit is behaviour, not a failed run.
        # The folder is evaluated as the agent left it; the row is flagged.
        out_d.update(ok=True, max_turns_hit=True, model_returned="|".join(listed))
        return out_d
    if res.get("is_error"):
        txt = "%s %s" % (res.get("subtype"), res.get("result"))
        out_d.update(ok=False, transient=True, auth=any(m in txt.lower() for m in AUTH_MARKS),
                     limit=any(m in txt.lower() for m in LIMIT_MARKS), error=txt[:400])
        return out_d
    if not main:
        out_d.update(ok=False, transient=True,
                     error="model mismatch: requested %s, modelUsage %s" % (model, listed))
        return out_d
    out_d.update(ok=True, model_returned="|".join(listed))
    return out_d


def tool_calls(events):
    """Flat list of tool calls in order: (index, name, input)."""
    calls = []
    for ev in events:
        if ev.get("type") != "assistant":
            continue
        for c in (ev.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                calls.append({"i": len(calls), "name": c.get("name"), "input": c.get("input")})
    return calls
