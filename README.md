# ai-agent-toolkit

Skills for AI agents. Works with Claude Code and Pi.

- **[critique-this](skills/critique-this/SKILL.md)**: challenge what a plan or decision takes for granted.
- **[date-time](skills/date-time/SKILL.md)**: check the clock instead of guessing the time.
- **[export-conversation](skills/export-conversation/SKILL.md)**: save the conversation as markdown for another model to analyze.
- **[farm-out](skills/farm-out/SKILL.md)**: write a prompt to paste into another AI chat, then use its reply.
- **[gemini-notebook-prompts](skills/gemini-notebook-prompts/SKILL.md)**: write research, report and audit prompts for Gemini Notebook (formerly NotebookLM).
- **[outside-perspective](skills/outside-perspective/SKILL.md)**: get a review from an AI that has none of the background.

## Install

Claude Code:

```bash
claude plugin marketplace add berzerk0/ai-agent-toolkit
claude plugin install ai-agent-toolkit@berzerk0
```

Pi:

```bash
pi install git:github.com/berzerk0/ai-agent-toolkit
```

## Use

Type `/ai-agent-toolkit:farm-out` in Claude Code or `/skill:farm-out` in Pi, followed by your request. The agent can also start `date-time` by itself; the others wait for you.

## Notes

- **farm-out:** [duck.ai](https://duck.ai) and [Proton Lumo](https://lumo.proton.me) are free and need no account (checked 2026-12-21). Paste by hand; duck.ai forbids automated use.
- **export-conversation:** exports may contain private details, so check them before sharing. To include the model's thinking, run `scripts/export_conversation.py` from the skill's folder in a terminal, with `--log <session log> --with-thinking`.
- **Python 3** is needed for exact exports and for linking citations in Gemini Notebook reports.

## Known limitations

- `export-conversation` hasn't been tried on a real Pi session.
- `outside-perspective` hasn't been tried with Pi as the reviewer.
- The current `gemini-notebook-prompts` output hasn't been run in Gemini Notebook.

## Credits

- The interview method in `gemini-notebook-prompts` comes from Matt Pocock's [`grilling`](https://github.com/mattpocock/skills) skill.
- `critique-this` was inspired by a skill called `challenge-my-thinking`, whose copy says it was ported from Mistral Vibe. None of its text is used.

[MIT license](LICENSE)
