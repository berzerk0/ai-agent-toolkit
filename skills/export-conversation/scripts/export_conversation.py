#!/usr/bin/env python3
"""Convert a Pi or Claude Code session log to one markdown file.

With no --log, exports the session this command runs in, up to the turn that
asked for the export. With --log, exports that whole log.

Exit codes: 0 exported, 2 bad arguments, 3 no usable log, 1 anything else.
Python 3.8+, standard library only. Check it with --self-test.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone

SKILL = "export-conversation"
SCRIPT = "export_conversation.py"
DONE = "Exported to: "  # printed on success; later exports look for it in the log
EDGE_LINES = 20
AGENT_NAMES = {"pi": "Pi", "claude-code": "Claude Code"}


class NoLog(Exception):
    pass


# ---------------------------------------------------------------- helpers

def parse_time(value):
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000, timezone.utc)
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return None


def show_time(t):
    return t.strftime("%Y-%m-%d %H:%M:%S") if t else ""


def size(text):
    n = len(text.encode("utf-8", "replace"))
    return f"{n} B" if n < 1024 else f"{n / 1024:.1f} KB"


def blocks_text(content):
    """Text of a message or tool result; anything else becomes a placeholder."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        content = [content]
    parts = []
    for b in content:
        if isinstance(b, str):
            parts.append(b)
        elif b.get("type") == "text":
            parts.append(b.get("text", ""))
        elif b.get("type") == "tool_reference":
            parts.append(f"[tool reference: {b.get('tool_name', '?')}]")
        else:
            kind = b.get("mimeType") or (b.get("source") or {}).get("media_type")
            parts.append(f"[{b.get('type', 'unknown')} left out{': ' + kind if kind else ''}]")
    return "\n".join(parts)


def read_jsonl(path):
    rows, bad = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows, bad


# ---------------------------------------------------------------- readers
#
# Both readers return a Session whose items are dicts with a `kind`:
#   user      text; invokes=True if it started this skill
#   text      assistant text
#   thinking  text ("" when the log holds none)
#   call      id, name, args
#   result    id, text, error
#   injected  what, text (only its size is ever written)
#   event     what, text (written, shortened unless `full`), call (optional)
#   compaction  text

class Session:
    def __init__(self, agent, path):
        self.agent, self.path = agent, path
        self.id = self.cwd = self.title = ""
        self.start = None
        self.items, self.notes, self.models = [], [], []
        self.subagents = []  # (description, call id, Session)

    def add(self, kind, time, **fields):
        self.items.append(dict(kind=kind, time=time, **fields))

    def model(self, name):
        if name and name != "<synthetic>" and name not in self.models:
            self.models.append(name)


def add_note(s, count, text):
    if count:
        s.notes.append(f"{count} {text}")


def read_pi(path, options):
    rows, bad = read_jsonl(path)
    if not rows or rows[0].get("type") != "session":
        raise NoLog(f"{path} is not a Pi session log")
    head, entries = rows[0], rows[1:]
    s = Session("pi", path)
    s.id, s.cwd, s.start = head.get("id", ""), head.get("cwd", ""), parse_time(head.get("timestamp"))
    add_note(s, bad, "unreadable log lines skipped")

    # The log is a tree. Keep the path from the newest entry back to the root.
    by_id = {e["id"]: e for e in entries if e.get("id")}
    if by_id:
        keep, current = set(), entries[-1].get("id")
        while current in by_id and current not in keep:
            keep.add(current)
            current = by_id[current].get("parentId")
        dropped = [e for e in entries if e.get("id") not in keep and e.get("type") == "message"]
        add_note(s, len(dropped), "messages on abandoned branches left out")
        entries = [e for e in entries if e.get("id") in keep]

    for e in entries:
        t, kind = parse_time(e.get("timestamp")), e.get("type")
        if kind == "session_info":
            s.title = e.get("name") or s.title
        elif kind == "compaction":
            s.add("compaction", t, text=e.get("summary", ""))
        elif kind == "branch_summary":
            s.add("event", t, what="summary of an abandoned branch", text=e.get("summary", ""))
        elif kind == "custom_message":
            pi_custom(s, t, e)
        elif kind == "message":
            pi_message(s, t, e.get("message") or {})
    return s


def pi_custom(s, t, m):
    what, text = f"extension message ({m.get('customType', '?')})", blocks_text(m.get("content"))
    s.add("event" if m.get("display") else "injected", t, what=what, text=text)


def pi_message(s, t, m):
    role, content = m.get("role"), m.get("content")
    if role == "user":
        text = blocks_text(content)
        skill = re.match(r'<skill name="([^"]+)" location="[^"]*">\n(.*?)\n</skill>(?:\n\n(.*))?$', text, re.S)
        if skill:
            name, body, args = skill.groups()
            s.add("user", t, text=f"/skill:{name} {args or ''}".strip(), invokes=name == SKILL)
            s.add("injected", t, what=f"skill {name}", text=body)
        else:
            s.add("user", t, text=text)
    elif role == "assistant":
        s.model(m.get("responseModel") or m.get("model"))
        for b in [{"type": "text", "text": content}] if isinstance(content, str) else content or []:
            if b.get("type") == "thinking":
                s.add("thinking", t, text=b.get("thinking", ""))
            elif b.get("type") == "toolCall":
                s.add("call", t, id=b.get("id"), name=b.get("name", "?"), args=b.get("arguments"))
            else:
                s.add("text", t, text=blocks_text([b]))
        if m.get("stopReason") in ("error", "aborted"):
            s.add("event", t, what=f"reply ended early ({m['stopReason']})", text=m.get("errorMessage") or "")
    elif role == "toolResult":
        s.add("result", t, id=m.get("toolCallId"), text=blocks_text(content), error=bool(m.get("isError")))
    elif role == "bashExecution":
        s.add("event", t, what=f"user ran a command (exit {m.get('exitCode')})",
              text=f"$ {m.get('command', '')}\n{m.get('output', '')}")
    elif role == "custom":
        pi_custom(s, t, m)
    # role "system" holds the system prompt: never exported


def read_claude(path, options, subagent=False):
    rows, bad = read_jsonl(path)
    entries = [r for r in rows if r.get("type") in ("user", "assistant", "attachment", "system") and r.get("uuid")]
    if not entries:
        raise NoLog(f"{path} is not a Claude Code session log, or is empty")
    s = Session("claude-code", path)
    s.id = os.path.basename(path)[:-len(".jsonl")]
    s.cwd = next((r["cwd"] for r in entries if r.get("cwd")), "")
    s.start = next((t for t in (parse_time(r.get("timestamp")) for r in entries) if t), None)
    for r in rows:
        if r.get("type") == "ai-title":
            s.title = r.get("aiTitle") or s.title
    add_note(s, bad, "unreadable log lines skipped")
    if not subagent:
        entries = [r for r in entries if not r.get("isSidechain")]
        entries, dropped = drop_rewound(entries)
        add_note(s, dropped, "log entries on abandoned (rewound) branches left out")

    boundary = None  # a compaction marker still waiting for its summary
    for r in entries:
        t = parse_time(r.get("timestamp"))
        if r["type"] == "system":
            if r.get("subtype") == "compact_boundary":
                boundary = r
                s.add("compaction", t, text="")
            elif r.get("subtype") != "api_error":  # automatic retries
                s.add("event", t, what=f"system notice ({r.get('subtype')})", text=str(r.get("content") or ""))
        elif r["type"] == "attachment":
            claude_attachment(s, t, r)
        elif r["type"] == "assistant":
            claude_assistant(s, t, r)
        elif r.get("isCompactSummary"):
            text = blocks_text(r["message"].get("content"))
            if boundary:
                next(i for i in reversed(s.items) if i["kind"] == "compaction")["text"] = text
                boundary = None
            else:
                s.add("compaction", t, text=text)
        else:
            claude_user(s, t, r, options)

    if options.with_subagents and not subagent:
        for sub in sorted(glob.glob(glob.escape(path[:-len(".jsonl")]) + "/subagents/**/agent-*.jsonl", recursive=True)):
            meta = {}
            try:
                with open(sub[:-len(".jsonl")] + ".meta.json", encoding="utf-8") as f:
                    meta = json.load(f)
            except (OSError, ValueError):
                pass
            try:
                child = read_claude(sub, options, subagent=True)
            except NoLog:
                continue
            s.subagents.append((meta.get("description") or child.id, meta.get("toolUseId"), child))
        s.subagents.sort(key=lambda x: (x[2].start is None, x[2].start))
    return s


def is_typed(r):
    """True for a prompt the user typed, not a tool result or an automatic message."""
    content = (r.get("message") or {}).get("content")
    return (r.get("type") == "user" and not r.get("isMeta") and not r.get("isCompactSummary")
            and (r.get("origin") or {}).get("kind", "human") == "human"
            and not (isinstance(content, list) and any(b.get("type") == "tool_result" for b in content)))


def drop_rewound(entries):
    """Drop typed prompts that fork off the active path, with all that follows them.

    Being off the path is not enough: parallel tool calls also fork the log.
    """
    def parent(r):
        return r.get("parentUuid") or r.get("logicalParentUuid")

    by_id = {r["uuid"]: r for r in entries}
    active, current = set(), next((r["uuid"] for r in reversed(entries) if r["type"] in ("user", "assistant")), None)
    while current in by_id and current not in active:
        active.add(current)
        current = parent(by_id[current])
    gone = set()
    for r in entries:
        if r["uuid"] not in active and (parent(r) in gone or (is_typed(r) and parent(r) in active)):
            gone.add(r["uuid"])
    return [r for r in entries if r["uuid"] not in gone], len(gone)


def claude_attachment(s, t, r):
    a = r.get("attachment") or {}
    if a.get("type") == "queued_command":  # arrived while the agent was working
        claude_message(s, t, blocks_text(a.get("prompt")), a.get("origin") or {})
    elif r.get("rendered"):  # absent when the model was not shown it
        s.add("injected", t, what=a.get("type", "?"),
              text="\n".join(blocks_text(x.get("content")) for x in r["rendered"]))


def claude_assistant(s, t, r):
    m = r.get("message") or {}
    content = m.get("content")
    if r.get("isApiErrorMessage"):
        s.add("event", t, what="API error", text=blocks_text(content))
        return
    s.model(m.get("model"))
    for b in [{"type": "text", "text": content}] if isinstance(content, str) else content or []:
        kind = b.get("type", "")
        if kind in ("thinking", "redacted_thinking"):
            s.add("thinking", t, text=b.get("thinking", ""))
        elif kind.endswith("tool_use"):
            s.add("call", t, id=b.get("id"), name=b.get("name", "?"), args=b.get("input"))
        elif kind.endswith("tool_result"):
            s.add("result", t, id=b.get("tool_use_id"), text=blocks_text(b.get("content")), error=bool(b.get("is_error")))
        else:
            s.add("text", t, text=blocks_text([b]))


def claude_user(s, t, r, options):
    content = (r.get("message") or {}).get("content")
    if isinstance(content, list) and any(b.get("type") == "tool_result" for b in content):
        for b in content:
            if b.get("type") == "tool_result":
                text = blocks_text(b.get("content"))
                if options.full and text.startswith("<persisted-output>"):
                    text = saved_output(s, r) or text
                s.add("result", t, id=b.get("tool_use_id"), text=text, error=bool(b.get("is_error")))
        content = [b for b in content if b.get("type") != "tool_result"]
        if not content:
            return
    text, origin = blocks_text(content), r.get("origin") or {}
    if origin.get("kind", "human") != "human":
        claude_message(s, t, text, origin)
    elif r.get("isMeta"):
        skill = (r.get("invokedSkill") or {}).get("name")
        if not skill and text.startswith("Base directory for this skill:"):
            skill = os.path.basename(text.split("\n", 1)[0].rstrip("/"))
        s.add("injected", t, what=f"skill {skill}" if skill else "reminder", text=text)
    else:
        claude_message(s, t, text, origin)


def saved_output(s, r):
    """Claude Code moves very large tool results to a file beside the log."""
    result = r.get("toolUseResult")
    path = result.get("persistedOutputPath") if isinstance(result, dict) else None
    folder = os.path.realpath(s.path[:-len(".jsonl")]) + os.sep
    if not path or not os.path.realpath(path).startswith(folder):
        return None
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def claude_message(s, t, text, origin):
    kind = origin.get("kind", "human")
    if kind == "peer":
        # The call that started a subagent has the subagent's id in its result.
        sender = origin.get("from")
        call = next((i["id"] for i in s.items if sender and i["kind"] == "result" and f"agentId: {sender}" in i["text"]), None)
        what = "subagent report" if origin.get("handback") else "message from another session"
        s.add("event", t, what=what, text=origin.get("handbackReportText") or origin.get("body") or text,
              call=call)
        return
    if kind == "task-notification" or text.lstrip().startswith("<task-notification>"):
        call = re.search(r"<tool-use-id>(.*?)</tool-use-id>", text)
        s.add("event", t, what="background task notice", text=text, call=call and call.group(1))
        return
    if kind != "human":
        s.add("event", t, what=f"message ({kind})", text=text)
        return

    for tag in ("system-reminder", "ide_opened_file", "ide_selection"):
        for found in re.findall(rf"^<{tag}>.*?</{tag}>\s*", text, re.S | re.M):
            s.add("injected", t, what=tag, text=found)
            text = text.replace(found, "")
    if not text.strip():
        return
    if text.startswith("[Request interrupted"):
        s.add("event", t, what="user interrupted", text="")
        return
    if re.match(r"\s*<(local-command-|bash-)(stdout|stderr)>", text):
        s.add("event", t, what="output of a command the user ran",
              text=re.sub(r"</?(local-command|bash)-(stdout|stderr)>", "", text))
        return
    shell = re.match(r"\s*<bash-input>(.*?)</bash-input>\s*$", text, re.S)
    if shell:
        text = "! " + shell.group(1)
    command = re.search(r"<command-name>/?(.*?)</command-name>", text)
    invokes = False
    if command and re.match(r"\s*<command-(name|message)>", text):
        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        text = f"/{command.group(1)} {args.group(1) if args else ''}".strip()
        invokes = command.group(1).split(":")[-1] == SKILL
    s.add("user", t, text=text, invokes=invokes)


# ---------------------------------------------------------------- exports

def trim_exports(s, live):
    """Shrink earlier exports to a marker. If live, cut the request now running."""
    items = s.items
    calls = {i["id"] for i in items if i["kind"] == "call" and SCRIPT in json.dumps(i["args"])}

    def finished(item):
        if item["kind"] == "result" and item["id"] in calls and not item["error"]:
            found = re.search(rf"^{DONE}(.+)$", item["text"], re.M)
            return found and found.group(1).strip()

    def next_user(start):
        return next((n for n in range(start, len(items)) if items[n]["kind"] == "user"), len(items))

    starts = [n for n, i in enumerate(items) if i.get("invokes")]
    spans, cut = [], None
    for k, start in enumerate(starts):
        limit = starts[k + 1] if k + 1 < len(starts) else len(items)
        done = next((n for n in range(start, limit) if finished(items[n])), None)
        if done is None and limit == len(items) and live:
            cut = start  # asked for, not finished: this is the running one
        else:
            path = finished(items[done]) if done is not None else None
            # Clarifying questions belong to the export, so run on past the path.
            end = next_user(done + 1 if done is not None else start + 1)
            spans.append((start, end, path))
    if live and cut is None:
        # The skill was not called by name, or the log lags: drop the last prompt.
        after = spans[-1][1] if spans else 0
        cut = next((n for n in range(len(items) - 1, after - 1, -1) if items[n]["kind"] == "user"), None)

    out, n = [], 0
    ends = {start: (end, path) for start, end, path in spans}
    while n < (len(items) if cut is None else cut):
        if n in ends:
            end, path = ends[n]
            out.append(dict(kind="export", time=items[n]["time"], path=path))
            n = end
        else:
            out.append(items[n])
            n += 1
    s.items = out
    add_note(s, len(spans), "earlier export request(s), each shown as one line")
    if cut is not None:
        s.notes.append("the turn that asked for this export is left out")


# ---------------------------------------------------------------- markdown

def fence(text, lang=""):
    longest = max((len(m) for m in re.findall(r"`{3,}", text)), default=2)
    ticks = "`" * (longest + 1)
    return f"{ticks}{lang}\n{text}\n{ticks}"


def shorten(text, full):
    lines = text.strip("\n").split("\n")
    hidden = len(lines) - 2 * EDGE_LINES
    if full or hidden <= 0:
        return "\n".join(lines), ""
    marker = f"[truncated: {hidden} of {len(lines)} lines omitted]"
    return "\n".join(lines[:EDGE_LINES] + [marker] + lines[-EDGE_LINES:]), " " + marker


def heading(level, *parts):
    return "#" * level + " " + " · ".join(p for p in parts if p)


def render_items(s, options, prefix="", first_user="User"):
    """Return (markdown, counts, numbers of each call id)."""
    results = {}
    for i in s.items:
        if i["kind"] == "result":
            results.setdefault(i["id"], i)
    out, counts, numbers = [], Counter(), {}
    tools, failed = Counter(), 0
    turn = call = 0
    in_reply = after_call = no_thinking = False

    def open_reply(t):
        nonlocal turn, call, in_reply, after_call, no_thinking
        if not in_reply:
            turn, call, in_reply, after_call, no_thinking = turn + 1, 0, True, False, False
            counts["assistant turns"] += 1
            out.append(heading(2, f"Turn {prefix}{turn}: Assistant", show_time(t)))

    for n, i in enumerate(s.items):
        kind, t = i["kind"], i["time"]
        level = 3 if in_reply else 2
        if kind == "user":
            turn, in_reply = turn + 1, False
            counts["user turns"] += 1
            out += [heading(2, f"Turn {prefix}{turn}: {first_user}", show_time(t)), i["text"]]
            first_user = "User"
        elif kind == "text" and i["text"].strip():
            open_reply(t)
            if after_call:  # keep it from reading as part of the tool result
                out.append(heading(3, "Text", show_time(t)))
            after_call = False
            out.append(i["text"])
        elif kind == "thinking" and options.with_thinking:
            if i["text"].strip():
                open_reply(t)
                out += [heading(3, "Thinking", show_time(t)), i["text"]]
                after_call = True
            elif not (in_reply and no_thinking):
                open_reply(t)
                no_thinking = after_call = True
                out += [heading(3, "Thinking", show_time(t)), "_Redacted or not stored in the log._"]
        elif kind == "call":
            open_reply(t)
            call, after_call = call + 1, True
            number = f"{prefix}{turn}.{call}"
            numbers[i["id"]] = number
            tools[i["name"]] += 1
            result = results.get(i["id"])
            status = "no result in log" if not result else "error" if result["error"] else "ok"
            failed += status == "error"
            args = json.dumps(i["args"], indent=2, ensure_ascii=False)
            out += [heading(3, f"Tool call {number}: {i['name']}", status, show_time(t)),
                    "**Arguments**\n" + fence(args, "json")]
            if result:
                text, marker = shorten(result["text"], options.full)
                out.append(f"**Result**{marker}\n" + (fence(text) if text else "_(empty)_"))
        elif kind == "injected":
            if n and s.items[n - 1]["kind"] == "injected":
                continue  # written with the first of the run
            run = []
            for j in s.items[n:]:
                if j["kind"] != "injected":
                    break
                run.append(f"{j['what']} ({size(j['text'])})")
            out.append(heading(level, "Event: injected context", ", ".join(run)))
            after_call = True
        elif kind == "event":
            about = numbers.get(i.get("call"))
            out.append(heading(level, f"Event: {i['what']}", about and f"for tool call {about}", show_time(t)))
            text, marker = shorten(i["text"], options.full)
            if text:
                out.append((marker.strip() + "\n" if marker else "") + fence(text))
            after_call = True
        elif kind == "compaction":
            in_reply = False
            counts["compactions"] += 1
            out += [heading(2, "Event: compaction", show_time(t)), i["text"] or "_No summary in the log._"]
        elif kind == "export":
            in_reply = False
            out.append(f"## Event: earlier export → {i['path'] or 'no file path in the log'}")
    counts["tool calls"], counts["failed"] = sum(tools.values()), failed
    return "\n\n".join(out), (counts, tools), numbers


def render(s, options, now):
    body, (counts, tools), numbers = render_items(s, options)
    per_tool = ", ".join(f"{name} {n}" for name, n in tools.most_common())
    times = [i["time"] for i in s.items if i["time"]]
    first = next((i["text"] for i in s.items if i["kind"] == "user"), "")
    title = " ".join((options.name or s.title or first or "untitled").split())
    chosen = [o for o in ("full", "with-thinking", "with-subagents") if getattr(options, o.replace("-", "_"))]
    if options.with_subagents and s.agent != "claude-code":
        s.notes.append("subagent transcripts are not available for this agent")
    table = [
        ("Agent", AGENT_NAMES[s.agent]),
        ("Model(s)", ", ".join(s.models) or "unknown"),
        ("Session", s.id),
        ("Working directory", s.cwd),
        ("Session start / end (UTC)", f"{show_time(s.start)} / {show_time(max(times)) if times else ''}"),
        ("Exported (UTC)", show_time(now)),
        ("Source", "Session log (exact)"),
        ("Options", ", ".join(chosen) or "defaults"),
        ("Counts", f"{counts['user turns']} user turns · {counts['assistant turns']} assistant turns · "
                   f"{counts['tool calls']} tool calls{f' ({per_tool})' if per_tool else ''} · "
                   f"{counts['failed']} failed · {counts['compactions']} compactions"),
        ("Notes", "; ".join(s.notes) or "none"),
    ]
    cells = "\n".join(f"| {k} | {' '.join(str(v).split()).replace('|', chr(92) + '|')} |" for k, v in table)
    out = [f"# Conversation export: {title[:100]}", f"| Field | Value |\n|---|---|\n{cells}", body]
    shown = 0
    for description, call_id, child in s.subagents:
        if s.items and call_id and call_id not in numbers:
            continue  # started by a part that was left out, or by another subagent
        shown += 1
        text, _, _ = render_items(child, options, prefix=f"S{shown}.", first_user="Prompt from the main agent")
        about = f" (tool call {numbers[call_id]})" if call_id in numbers else ""
        out += [f"# Subagent S{shown}: {description}{about}", f"Model(s): {', '.join(child.models) or 'unknown'}", text]
    return "\n\n".join(p for p in out if p) + "\n"


# ---------------------------------------------------------------- command line

def find_log(agent):
    """The current session's log, from what the agent sets for its commands."""
    pi, claude = os.environ.get("PI_SESSION_FILE"), os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not agent:
        if pi and claude:
            raise NoLog("both Pi and Claude Code variables are set: rerun with --agent pi or --agent claude-code")
        agent = "pi" if pi else "claude-code"
    if agent == "pi":
        if pi and os.path.isfile(pi):
            return agent, pi
        raise NoLog("PI_SESSION_FILE is not set or has no file (needs Pi 0.82.0+ and a saved session)")
    if not claude:
        raise NoLog("no session variable from Pi or Claude Code is set")
    root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    found = glob.glob(os.path.join(glob.escape(root), "projects", "*", glob.escape(claude) + ".jsonl"))
    if not found:
        raise NoLog(f"no Claude Code log for session {claude} under {root}")
    return agent, max(found, key=os.path.getmtime)


def guess_agent(path):
    rows, _ = read_jsonl(path)
    return "pi" if rows and rows[0].get("type") == "session" else "claude-code"


def write_new(s, options, text):
    """Write to a name that is not taken, so earlier exports are never replaced."""
    if options.out.endswith(".md"):
        base = options.out[:-len(".md")]
    else:
        # Pi's ids start with a timestamp, so the end is the distinctive part.
        short = s.id[-8:] if s.agent == "pi" else s.id[:8]
        stamp = s.start.strftime("%Y-%m-%dT%H%M%SZ") if s.start else "unknown"
        slug = re.sub(r"[^\w-]+", "-", options.name).strip("-")[:60]
        base = os.path.join(options.out, "_".join(p for p in (stamp, s.agent, short, slug) if p))
    base = os.path.abspath(os.path.expanduser(base))
    os.makedirs(os.path.dirname(base), exist_ok=True)
    n = 1
    while True:
        path = f"{base}{f'_{n}' if n > 1 else ''}.md"
        try:
            with open(path, "x", encoding="utf-8", errors="replace") as f:
                f.write(text)
            return path
        except FileExistsError:
            n += 1


def git_exposed(path):
    """True if the file sits in a git repo that does not ignore it."""
    try:
        code = subprocess.run(["git", "-C", os.path.dirname(path), "check-ignore", "-q", path],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except OSError:
        return False
    return code == 1  # 0 ignored, 128 not a repo


def export(agent, path, options, live):
    s = {"pi": read_pi, "claude-code": read_claude}[agent](path, options)
    trim_exports(s, live)
    if live:
        last = max((i["time"] for i in s.items if i["time"]), default=None)
        s.notes.append(f"covers the log up to {show_time(last) or 'its start'}")
    return write_new(s, options, render(s, options, datetime.now(timezone.utc)))


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--full", action="store_true", help="keep tool results whole")
    p.add_argument("--with-thinking", action="store_true", help="include the model's thinking; run this one yourself in a terminal "
                   "with --log, because asking a model for it can end the session")
    p.add_argument("--with-subagents", action="store_true", help="include subagents' transcripts")
    p.add_argument("--out", default="conversation-exports", help="folder, or a path ending in .md")
    p.add_argument("--name", default="", help="descriptive name for the title and filename")
    p.add_argument("--agent", choices=sorted(AGENT_NAMES), help="only needed if asked for")
    p.add_argument("--log", help="export this log instead of the current session")
    p.add_argument("--self-test", action="store_true", help="run on made-up logs and exit")
    return p


def main():
    options = parser().parse_args()
    if options.self_test:
        return self_test()
    try:
        if options.log:
            agent, path = options.agent or guess_agent(options.log), options.log
        else:
            agent, path = find_log(options.agent)
        written = export(agent, path, options, live=not options.log)
    except (NoLog, FileNotFoundError) as e:
        print(f"No usable log: {e}", file=sys.stderr)
        return 3
    print(f"{DONE}{written}")
    print(f"Size: {size(open(written, encoding='utf-8').read())}")
    if git_exposed(written):
        print("Warning: this file is in a git repository that does not ignore it.")
    return 0


# ---------------------------------------------------------------- self-test

def self_test():
    import tempfile

    def check(name, ok):
        print(("ok    " if ok else "FAIL  ") + name)
        failures.append(name) if not ok else None

    def run(agent, rows, live=True, *flags):
        path = os.path.join(tmp, "0123456789abcdef.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + '\n{"half a li')
        options = parser().parse_args(["--out", os.path.join(tmp, "out"), *flags])
        written = export(agent, path, options, live)
        with open(written, encoding="utf-8") as f:
            return written, f.read()

    failures = []
    long = "\n".join(f"line {n}" for n in range(1, 101))
    clock = iter(range(10 ** 6))

    def stamp():
        n = next(clock)
        return f"2026-01-02T03:{n // 60:02d}:{n % 60:02d}.000Z"

    # -- Claude Code
    def c(uid, parent, kind, content=None, **extra):
        row = dict(type=kind, uuid=uid, parentUuid=parent, timestamp=stamp(), cwd="/work", **extra)
        if content is not None:
            row["message"] = dict(role=kind, content=content, model="model-a")
        return row

    def ask(args=""):
        return f"<command-message>x:{SKILL}</command-message>\n<command-name>/x:{SKILL}</command-name>\n<command-args>{args}</command-args>"

    def use(i, name, **args):
        return [dict(type="tool_use", id=i, name=name, input=args)]

    def got(i, text, error=False):
        return [dict(type="tool_result", tool_use_id=i, content=text, is_error=error)]

    human = dict(origin=dict(kind="human"))
    claude = [
        dict(type="ai-title", aiTitle="Made-up | title"),
        c("a1", None, "attachment", attachment=dict(type="instructions"), rendered=[dict(content="SECRET-INSTRUCTIONS")]),
        c("a2", "a1", "attachment", attachment=dict(type="prompt_snapshot", text="SYSTEM-PROMPT")),
        c("u1", "a2", "user", "first question", **human),
        c("r1", "u1", "user", "rewound question", **human),
        c("r2", "r1", "assistant", [dict(type="text", text="rewound answer")]),
        c("u2", "u1", "assistant", [dict(type="thinking", thinking="PRIVATE-THOUGHT")]),
        c("t1", "u2", "assistant", use("c1", "Bash", command="seq 100")),
        c("t2", "t1", "assistant", use("c2", "Read", file="nope")),
        c("t3", "t1", "user", got("c1", long)),  # off the active path: parallel call
        c("t4", "t2", "user", got("c2", "```\nfenced\n```\nagentId: sub1", True)),
        c("t5", "t4", "attachment", attachment=dict(type="queued_command", prompt="hand-back", origin=dict(
            kind="peer", handback=True, handbackReportText="THE-REPORT", **{"from": "sub1"})), rendered=[{}]),
        c("t6", "t5", "assistant", [dict(type="text", text="text after calls")]),
        c("e1", "t6", "user", ask(), **human),
        c("e2", "e1", "assistant", [dict(type="text", text="WHICH-OPTION?")]),
        c("e3", "e2", "user", "CLARIFYING-ANSWER", **human),
        c("e4", "e3", "assistant", use("c3", "Bash", command=f"python3 {SCRIPT}")),
        c("e5", "e4", "user", got("c3", f"{DONE}/work/old.md\nSize: 1 B")),
        c("e6", "e5", "assistant", [dict(type="text", text="EXPORT-REPLY")]),
        c("u3", "e6", "user", "second question", **human),
        c("b1", None, "system", subtype="compact_boundary", logicalParentUuid="u3"),
        c("b2", "b1", "user", "THE-SUMMARY", isCompactSummary=True),
        c("u4", "b2", "assistant", [dict(type="text", text="second answer")]),
        c("x1", "u4", "user", ask("full"), **human),
        c("x2", "x1", "assistant", use("c4", "Bash", command=f"python3 {SCRIPT}")),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path, md = run("claude-code", claude)
        check("claude: filename", os.path.basename(path) == "2026-01-02T030000Z_claude-code_01234567.md")
        check("claude: turns and title", "Turn 1: User" in md and "first question" in md and r"Made-up \| title" not in md.split("\n")[2])
        check("claude: rewound branch left out", "rewound question" not in md and "rewound answer" not in md and "2 log entries on abandoned" in md)
        check("claude: parallel call kept and shortened", "[truncated: 60 of 100 lines omitted]" in md and "line 20\n" in md and "line 21\n" not in md and "line 81\n" in md)
        check("claude: failed call", "Tool call 2.2: Read · error" in md and "1 failed" in md)
        check("claude: fence outgrows content", "````\n```\nfenced" in md)
        check("claude: injected context is size only", "instructions (19 B)" in md and "SECRET-INSTRUCTIONS" not in md)
        check("claude: no system prompt or thinking", "SYSTEM-PROMPT" not in md and "PRIVATE-THOUGHT" not in md)
        check("claude: subagent report tied to its call", "subagent report · for tool call 2.2" in md and "THE-REPORT" in md)
        check("claude: earlier export is one line", "earlier export → /work/old.md" in md and not re.search("WHICH-OPTION|CLARIFYING|EXPORT-REPLY", md))
        check("claude: work after an export kept", "second question" in md and "second answer" in md)
        check("claude: compaction", "## Event: compaction" in md and "THE-SUMMARY" in md and "1 compactions" in md)
        check("claude: own request left out", SKILL not in md and "Tool call 6" not in md)
        check("claude: half-written line noted", "1 unreadable log lines" in md)
        again, md = run("claude-code", claude, True, "--full", "--with-thinking")
        check("repeat export gets a new name", again != path and again.endswith("_2.md") and os.path.exists(path))
        check("full and with-thinking", "line 50\n" in md and "PRIVATE-THOUGHT" in md)
        named, md = run("claude-code", claude, True, "--name", "My talk/1")
        check("name in title and filename", named.endswith("_My-talk-1.md") and md.startswith("# Conversation export: My talk/1"))
        _, md = run("claude-code", claude, False)
        check("--log keeps the last request", "earlier export → no file path in the log" in md)

        # -- Pi
        def p(uid, parent, kind="message", **extra):
            return dict(type=kind, id=uid, parentId=parent, timestamp=stamp(), **extra)

        def said(role, content, **extra):
            return dict(message=dict(role=role, content=content, **extra))

        skill = f'<skill name="{SKILL}" location="/s/SKILL.md">\nSKILL-BODY\n</skill>\n\nfull'
        pi = [
            dict(type="session", version=3, id="0123-456789ab", timestamp="2026-01-02T03:00:00.000Z", cwd="/work"),
            p("1", None, **said("system", "SYSTEM-PROMPT")),
            p("2", "1", **said("user", "pi question")),
            p("3", "2", **said("assistant", [dict(type="text", text="old branch")], model="model-b")),
            p("4", "2", **said("assistant", [dict(type="thinking", thinking=""), dict(type="toolCall", id="k", name="bash", arguments=dict(command="ls"))], model="model-b")),
            p("5", "4", **said("toolResult", [dict(type="text", text="pi output"), dict(type="image", data="BASE64", mimeType="image/png")], toolCallId="k", isError=False)),
            p("6", "5", "compaction", summary="PI-SUMMARY", systemMessage=dict(content="SYSTEM-PROMPT")),
            p("7", "6", "custom_message", customType="ext", content="HIDDEN", display=False),
            p("8", "7", **said("assistant", [dict(type="text", text="pi answer")], model="model-b")),
            p("9", "8", **said("user", skill)),
        ]
        path, md = run("pi", pi, True, "--with-thinking")
        check("pi: filename", os.path.basename(path) == "2026-01-02T030000Z_pi_456789ab.md")
        check("pi: turns, call and result", "pi question" in md and "Tool call 2.1: bash · ok" in md and "pi output" in md and "pi answer" in md)
        check("pi: abandoned branch left out", "old branch" not in md and "1 messages on abandoned" in md)
        check("pi: image placeholder", "[image left out: image/png]" in md and "BASE64" not in md)
        check("pi: compaction, no system prompt", "PI-SUMMARY" in md and "SYSTEM-PROMPT" not in md)
        check("pi: hidden message is size only", "extension message (ext) (6 B)" in md and "HIDDEN" not in md)
        check("pi: missing thinking noted", "_Redacted or not stored in the log._" in md)
        check("pi: own request left out", "SKILL-BODY" not in md and SKILL not in md)
    print(f"{len(failures)} failed" if failures else "all passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
