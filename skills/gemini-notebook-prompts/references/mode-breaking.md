# Breaking mode — fast-moving subjects and update runs

Load this file when the brief's **Freshness** answer is *breaking*: the subject is moving fast enough that last week's sources may already be superseded, official announcements arrive before their details, and the user expects to come back for updates. Everything in the core files still applies; this file adds rules (B-) and the **update set** (U-).

## Contents
- Extra questions for the interview
- Rules (B-1 to B-7)
- Update set (U-1 to U-5) + skeletons
- Before delivering

---

## Extra questions for the interview

Add these to the later decisions:
- **Windows per evidence type** (B-1): which kinds of evidence need the newest window, and which can be older.
- **Pending-change section** (B-2): yes by default, with stage labels.
- **Starting sources** (B-4): pages from the last few days the user already knows about.
- **Update plan** (U-1 to U-5): change reports between full runs, a watch list, and the user deciding when to run everything again.

---

## Rules

**B-1. Set a time window per evidence type.**
One window for everything either starves the newest evidence or lets stale evidence dominate it. Give each kind of evidence its own start date in one Temporal window block (S-14), and exempt documents that are still the current version regardless of age.
*E.g. "Window: newly disclosed findings from [date of first disclosure]; forecasts and estimates from [6 months back]; guidance and product behavior from [12 months back]. Documents still in their current version count regardless of date. An older study counts when a source inside its window cites it as current."*

**B-2. Put pending changes in one section with stage labels.**
Fast-moving subjects produce announcements before texts, drafts before finals, and commentary before either. Give the report a "What's Changing Next" section whose entries carry a Stage field: **Final / Draft or under comment / Announced — no text yet / Speculation**. Labels live only in that field, and speculation appears only in that section (R-T1, A-T1).

**B-3. Separate confirmed from projected, and keep withheld details as speculation.**
When an authority discloses that something is wrong but withholds the details, commentators fill the gap and reports repeat their guesses as fact. Split findings by evidence status (SKILL.md § Report shape), and give the report a rule: "Any claim about details an official source has withheld stays in What's Changing Next as Stage: Speculation until an official source states it."
An official body announcing *its own action* is fact, even when the action hints at the withheld detail: a regulator withdrawing approval for a product is evidence of the withdrawal, not confirmation that the product is the undisclosed problem. Report the action in the main sections and keep the inferred cause as Speculation.

**B-4. Add the newest sources by hand.**
Deep Research can miss pages published in the last few days (shared.md § Surfaces). Before the research run, add the primary pages the user already knows about as URL sources, and say so in the runbook.

**B-5. Date everything.**
Title the report "as of [date]". In the report rules, tag any claim whose only source predates its window `[stale]`. When a dimension misses its floor inside its window, the research prompt extends to older sources and records them as stale; the audit then opens that section with "Insufficient current evidence: [N] sources within window" and keeps the stale claims below it.

**B-6. Don't build the user's hunch into the search.**
A user who suspects a change is coming wants to know whether it is. Phrase the dimension so "none found" is a valid result (DR-25), and record each item's stage as published.

**B-7. Restart or update.**
Run an update (below) when new events add or change findings. Restart from the interview when they change the brief: a new kind of risk, a new scope, or sections that no longer fit.

---

## Update set

Use it after a full run has produced an audited, dated report. It writes a **change report**, not a new full report: short, quick to audit, and explicit about what moved.

**U-1. The previous report is a baseline, never evidence.**
Convert the saved audited report (named per S-11) to a source in the same notebook. The update report compares against it but cites only new sources; the update audit enforces this. Leave it unchecked for every other report.

**U-2. The update research prompt starts the day after the previous report's date and carries a watch list.**
Deep Research can't read the notebook, so the user pastes the open items (the previous report's What's Changing Next and gap entries) into a slot. The prompt checks each item and looks for new developments in the same areas. The date window keeps most duplicates out (S-8); tell the user to import cited sources only.

**U-3. The change report has fixed sections.**
Summary of changes → New → Status or stage changed → Contradicts the previous report → Watch-list items with no change found → Sources. Each changed item states what the previous report said, naming it as the baseline, then what is true now with new hooks.

**U-4. The update audit is the normal audit plus one rule.**
Copy the contract blocks from the main report prompt verbatim, and add to Priority: "Hooks cite only sources dated after [previous report date]. The previous report appears only as the named baseline in Previously fields, never as a hook."

**U-5. The user decides when to run everything again.**
Have the change report's summary end with "Consider a full rerun" when three or more sections of the previous report are affected. Don't schedule full runs unless the user asks. In the runbook, say when an update is worth running: after an announcement on a watch-list item, or when the user is about to rely on the report again. To start one, the user tells you "update [Report name]" with the date of the last audited report and its watch-list entries, or runs the update set as delivered.

### Update research prompt — skeleton

```text
Current date: [Month D, YYYY]. Previous report: [Report name] — [YYYY-MM-DD].
Find developments on [topic] published after [previous report date], for [audience], across exactly [N] research dimensions.

Window: extract data exclusively from [day after previous report date] onward.

Execution Rules (all dimensions):
- [Same metadata, cross-verification, original-document, and skepticism rules as the main research prompt.]
- For each watch-list item, report its current status with a source, or state "No change found" with queries attempted.

Watch list (from the previous report):
[paste What's Changing Next and gap entries]

Research Dimensions ([N] total — do not add, combine, or omit):
1. Locate at least [2] independent instances of status changes for the watch-list items: [artifact nouns].
2. Locate at least [2] independent instances of new [developments in the main report's areas]: [artifact nouns]. If none exist, state "No new developments found".
...
```

### Change report prompt — skeleton (Configure Chat)

Use the main report prompt's PERSONA, TONE, and RULES blocks verbatim, then:

```text
<OUTPUT>
Raw plaintext markdown only. Title line: "[Report name] — changes since [previous date], as of [current date]".

## Summary of changes
What moved and why it matters. When three or more sections of the previous report are affected, end with "Consider a full rerun."

## New
## Status or stage changed
## Contradicts the previous report
Each entry:
- Change: [what]
- Previously: [what the baseline said] ([Report name], [previous date])
- Now: [what is true now] [hook]
- Stage: [label, for pending items]

## Watch-list items with no change found
## Sources
List each cited source once, by its hook. Links are added after the audit.
</OUTPUT>
```

**Trigger:** "Generate the change report using my active custom instructions for TARGET TOPIC: [Report name] — changes since [previous date]". The audit trigger and source-list trigger are the standard ones, naming the change report.

---

## Before delivering

- Each evidence type has its own window, in one block (B-1).
- The pending-change section exists, with stage labels confined to its Stage field (B-2), and withheld details are held as speculation (B-3).
- The runbook lists hand-added starting sources (B-4).
- No dimension presupposes the user's expected answer (B-6).
- The update set is included: research prompt with a watch-list slot, change report prompt, the audit's extra rule, and triggers (U-1 to U-4).
