---
name: export-conversation
description: Save this conversation, with its turns and tool calls, to a markdown file that another model can analyze.
disable-model-invocation: true
---

# Export Conversation

Write a record of the visible conversation and tool activity to a markdown file. A script converts the agent's own session log where there is one, so leave the converting to it.

## 1. Read the options

| The user asks for | Script flag |
|---|---|
| `full`: tool results whole, instead of their first and last 20 lines | `--full` |
| `with-subagents`: subagents' whole transcripts (Claude Code only) | `--with-subagents` |
| a folder, or a path ending in `.md` | `--out PATH` |
| a name for the export | `--name "NAME"` |

By default the file goes in `conversation-exports/` in the working directory. If you can't tell what an option means, stop and ask.

## 2. Run the script

From the working directory, using whatever tool you have for running commands:

```bash
python3 <this skill's folder>/scripts/export_conversation.py [flags]
```

- **It prints `Exported to:`**: go to step 4.
- **It asks for `--agent`**: rerun it with the agent you are.
- **It says `No usable log`, or it can't run at all**: go to step 3.
- **Any other error**: show the user the error, then go to step 3.

## 3. Only if there is no export yet: write it from context

First tell the user that this export will be reconstructed from your context, so it won't be exact. If you can't write files, ask before putting the whole export in your reply, because it can be very long.

Write the file yourself, in this layout:

````markdown
# Conversation export: <name or one-line topic>

| Field | Value |
|---|---|
| Agent | <agent> |
| Model(s) | <if known> |
| Working directory | <path> |
| Exported (UTC) | <from the clock, or "unknown"> |
| Source | Reconstructed from context (not exact) |
| Options | <options in use, or "defaults"> |
| Notes | <compactions, gaps, anything left out> |

> This export was written by the model from its context window. Wording, order and tool output may differ from what happened.

## Turn 1: User

<text>

## Turn 2: Assistant

<text>

### Tool call 2.1: <tool> · <ok or error>

**Arguments**
```json
{}
```

**Result** [truncated: N of M lines omitted]
```
<first and last 20 lines, or all of it with `full`>
```

## Event: compaction

<the summary>
````

- **Cover every turn you can see**, up to but not including the request for this export. Copy the text; don't summarize it.
- **Shrink an earlier export** in this conversation to one line: `## Event: earlier export → <its path>`.
- **Record background material** (reminders, project instructions, loaded skills) as one line saying what it was: `## Event: injected context · <what>`.
- **If you can't include something**, say so in one line under Notes and carry on.
- **Name the file** `<time>_<agent>_<name>.md`, with the time from `date -u +%Y-%m-%dT%H%M%SZ`. If you can't run a command, use `unknown_<agent>_<six random characters>.md`. Never estimate the time.

## 4. Reply

Keep it short:

- The file's path.
- "This export is for your eyes only: it may contain sensitive information, and nothing has been removed." Say this in the reply, not in the file.
- Any warning the script printed about git. Leave `.gitignore` for the user to change.
- After step 3 only: the agent's own export command, if it is one of these. Pi: `/export`. Codex: `/export`. Hermes: `/save md`. GitHub Copilot CLI: `/share file`.
