---
name: gemini-notebook-prompts
description: >-
  Interviews you about a research topic, then writes the prompts to run in Gemini Notebook (formerly NotebookLM): research, report and audit, with step-by-step instructions. Can also update an earlier report or fix prompts that gave a bad one.
disable-model-invocation: true
---

# Gemini Notebook Prompts

Your job here is to **write prompts that Gemini Notebook runs**. Gemini Notebook gathers the evidence, synthesizes the report, and corrects it. Unless the user explicitly asks in this session, do not research the topic, search the web, or summarize sources. The reason: the user's notebook corpus is the ground truth for the whole pipeline. Facts that you bring in from outside bypass the pipeline's verification and blur which claims came from where.

You may use your general knowledge of the field to make **proposals**: recommended answers in the interview, report sections, evidence angles, and search vocabulary such as artifact nouns and sub-terms (DR-11, DR-18, DR-20). Label each one as a proposal, and list any proposal the user never explicitly confirmed under Flags. Proposals shape the prompts; they never become findings or claims inside them.

Out of scope: prompts for other tools (ChatGPT, Perplexity, or Gemini Deep Research outside Gemini Notebook), Gemini Notebook Audio/Video Overview prompts, and reports that map opinions (who holds which view, and how strongly). These prompts are built to establish facts; if the user wants the spread of opinion, say so before going on.

Rule IDs (S-, L-, DR-, R-, R-T, A-, A-T, B-, U-, D-, W-) are defined in the reference files. Each rule family is numbered in order with no gaps. When a rule is retired or added, renumber its family and update every reference in the same edit. Square brackets in skeletons mean "fill with this run's value", and `[Sources]` is the only section every report must have (except in the native-citations variant).

## Glossary

- **Hook**: a short citation tag the report writes after each claim, `[Publisher/Author (YYYY-MM)]`; later swapped for a link (L-1).
- **Dimension**: one search angle in the Deep Research prompt ("Locate at least 3 instances of X: where X's evidence lives"). Each evidence-bearing report section is fed by at least one dimension.
- **Artifact nouns**: the concrete places evidence lives (release notes, court filings, annual reports), appended to a dimension so the search finds evidence rather than commentary.
- **Contract block**: text that must be identical in the report and audit prompts (tone, hedging, terms, sources lines).
- **Tag**: a bracketed lowercase label placed after a hook, such as `[stale]` or `[secondary only]`.
- **Sharpen mode**: fixing an existing prompt set from a bad output (§ Sharpen mode).
- **Update set**: breaking mode's prompts for a change report after a full run (mode-breaking.md).

## The pipeline

```
Web mode:    Deep Research ──► user picks imports on the results screen (one notebook per run, S-8);
             the Deep Research report itself stays unticked while writing (S-12)
Corpus mode: Research prompt (Configure Chat) + trigger ──► research notes saved as a source
      │
Test run: one short section through report + audit (S-10)
      │
Report prompt (Configure Chat) + short trigger (chat box) ──► first-pass draft with hooks
      │
Audit prompt (Configure Chat swapped, chat history KEPT) + trigger ──► corrected report, hooks kept
      │
Source-list trigger (Configure Chat cleared) ──► URL table ──► script links hooks (L-1)
      │
Save with a dated, descriptive name ► reset ► next report
```

"Configure Chat" means Gemini Notebook's custom-instructions field; shared.md § Surfaces gives the exact UI path. The three prompts form one system, and each consumes what the previous one produced. Always deliver all three, including in sharpen mode (except in the light setting), and mark any prompt you didn't change as `unchanged`.

**Modes.** Two settings change the pipeline; ask about both in the first batch (Step 1, First decisions):
- **Freshness** — *stable* (default) or *breaking*. Breaking loads `references/mode-breaking.md`: time windows per evidence type, stage labels, speculation containment, hand-seeded sources, and the **update set** for later runs.
- **Reliance** — *full* (default) or *light*. See § Light setting.

**Keep the skill general.** Lessons from any one run go into these files as general rules, with examples from unrelated subjects. Never copy a run's topic vocabulary into the skill. This applies to examples inherited from earlier guides too: when editing a rule, check that its example would make sense for a topic with no vendors, no software, and no regulator. Search angles that only fit some topics (contradiction, gaps) are defaults to drop when they don't apply, not requirements.

### Contracts between the prompts

| Contract | Deep Research | Report | Audit |
|---|---|---|---|
| **Coverage** | ≥1 dimension feeds every evidence-bearing report section (thematic, not 1:1) | sections defined | can't add omitted content (A-5) |
| **Citation** | captures publisher, named author, full URL, publication month, 10–15 word verbatim anchor | emits hooks `[Publisher/Author (YYYY-MM)]`, one source per hook, with a filled example | keeps the same hooks unchanged; links are added afterward by the source-list step (L-1) |
| **Claim sources** | when a secondary source summarizes an official requirement, also records the original (S-26) | claim-source map in the Sources line; `[secondary only]` tag | identical Sources line; checks and adds missing tags |
| **Sections** | — | section names, including `[Sources]` | the same section names, word for word |
| **Sources** | — | Sources line: banned list, allow-list, claim policies (asked each run) | identical Sources line |
| **Labels** (taxonomy only) | — | formal label confined to named fields | preserves that exact scope |
| **Register** | — | tone block + hedging sentence + Terms line | identical; audit appends the sparse-corpus exception after the hedging sentence |
| **Gaps** | gap dimension (DR-23) | names the section that reports gap findings | keeps that section |
| **Vocabulary** | "URLs" (web) / "documents" (corpus) | — | — |

**Contract blocks are copied verbatim** from the report prompt into the audit prompt: the tone block, the hedging sentence, the Terms line, and the Sources line. Densifying the audit (A-2) never touches them, because any rewording breaks the contract.

**Native-citations variant** (if the user drops hooks, or the source-list step can't return URLs): remove report rule 2's hook format and keep its primary-publisher sentence. Remove the `[Sources]` section from the report. Change the audit Citations parameter to "Cross-check quantitative claims and named sources; mark unverifiable ones [unverified]". Skip the source-list step. DR-6 still captures metadata, because native citations point at imported sources. Native citation bubbles may not carry URLs when the report is copied out of the notebook (unverified), so tell the user to check before relying on them.

## Step 1 — Interview: refine the ask

Read `references/shared.md` before the first batch: the questions below cite its rules. Read `references/mode-breaking.md` as soon as the user chooses breaking mode.

The reader the report is written for (S-25) is the report's audience unless the brief says otherwise.

**Keep asking until you and the user would describe the finished report the same way**: what it is for, who reads it, and what they will do with it. Anything left vague here gets worse at each stage: loose search angles, then thin evidence, then an audit with nothing to check against.

Some answers change which other questions are worth asking, so ask in **batches**. From the decisions listed below, pick every one that is **ready**: nothing it depends on (shown in parentheses) is still unanswered. Send all the ready questions in one message, each with a recommended answer. Keep the numbering going from batch to batch. Then stop and wait for the reply.

If the user hasn't named a topic, ask for it first, on its own.

If one question's answer could change another, hold the second for the next batch. After each reply, drop questions that no longer apply and work out what is ready now.

**Check what you already have before asking.** If the answer is in this conversation, the user's files or a pasted source list, read it there. **Don't research the topic**: no web searches, and don't open the links in a source list. Research is Gemini Notebook's job. Ask the user about everything they need to decide.

Get today's date with the `date-time` skill, or run `date +%F` if that skill isn't installed, and state it.

Lay out each question like this, with the recommended choice in italics:

```
**3. <title>**
<question>
- **a)** *<choice> (recommended)*: <why, in a few words>
- **b)** <choice>
```

When there are no set choices, replace the list with one line:

```
- *Recommended:* <answer, and why in a few words>
```

Decisions marked *needs the user's answer* are asked every run and have no default. Say so in the title and recommend nothing:

```
**7. <title>** (needs your answer)
<question>
- *No recommendation:* reply with a list or "none".
```

When the user replies "yes" or "ok" to a question, they accept its recommended answer, whatever kind of question it was. Questions marked "needs your answer" are the exception: "ok" doesn't settle them. Skip one whose premise is empty: with no banned sources, don't ask how to treat banned-source claims.

**Fast path:** If the user replies `defaults`, accept the recommended answers for this batch and every later one, *except the questions marked "needs your answer"*. Ask those in a final batch, with a follow-up if one of them depends on another's answer. Then show the brief and ask "confirm or edit?" once. The brief is confirmed before drafting on every path, fast or not.

### Decisions to settle

**First decisions** (usually the first batch):
- **Purpose**: what decision or question will the report serve, and who reads it? This sets the role statement, the register, and *the reader* the inline-definition rule targets (S-25).
- **Scope**: geography, the definition of the population (what "small", "enterprise", and so on mean), and the boundary of the subject (what counts as in or out).
- **Freshness**: is the subject stable, or is it moving fast enough that sources from last week may already be superseded? *Breaking* loads mode-breaking.md and adds its questions to later batches.
- **Reliance**: will anyone besides the user rely on the result, such as a client, a team or a decision? If not, offer the light setting.
- **Topics**: one topic or a series? A series means one Deep Research prompt per topic. When one subject needs several research runs (e.g. an overview run and a hands-on run), give each run its own notebook (S-8). The report trigger always carries the `TARGET TOPIC: [Name]` slot; with a single topic, fill in its name.
- **Mode**: *web* means Deep Research over the web ("URLs"). *Corpus* means a research prompt in Configure Chat, run over the notebook's uploaded documents ("documents"), whose output is saved as research notes (see deep-research.md § Corpus mode). *Both* means one prompt per mode, each with its own vocabulary.
- **Starting material**: does the user have existing Gemini Notebook prompts, or outputs those prompts produced? If so, switch to **sharpen mode** (below). Source documents the user has uploaded aren't starting material; they belong to Mode.

**Later decisions.** Each one needs the decisions in parentheses settled first.
- **Temporal window** (Purpose): a hard start date, with a recency band inside it (default: the most recent 12 months). Breaking mode sets a window per evidence type instead (mode-breaking.md B-1).
- **Report shape** (Purpose, Scope): the sections and required fields, what each section opens with, and the key fields that need causal templates. Always include a `[Sources]` section for the audit's bibliography. When risks or findings differ in how well established they are, split sections by **evidence status** (confirmed or disclosed vs. projected or estimated), not by how the finding came about. Mixing them lets estimates read as facts.
- **Report names** (Purpose, Topics): a descriptive name per report, never "Report A". Saved copies add the date and stage, e.g. "[Name] — YYYY-MM-DD (audited)" (S-11).
- **Claim-source map** (Scope, Report shape): for each kind of claim the report makes, which kind of source must back it. E.g. requirements and deadlines → the issuing body; product behavior → the maker's documentation; measured figures → the measurement study; estimates → the paper or official assessment. A claim backed only by a secondary summary gets `[secondary only]` (S-26). Ask this before Banned sources: a broad allow-list ("official vendor blogs are fine") otherwise admits vendors summarizing other bodies' rules.
- **Taxonomy** (Report shape): does the report classify items into named categories? If so, collect the labels, any exception syntax, and which fields own the formal label.
- **Evidence balance** (Scope, Report shape): positive and negative angles; the **interested parties** whose claims need independent checking (vendors, agencies, advocacy groups, official bodies — whatever fits the topic; this fills DR-21 and DR-22). Settle two common splits (S-27). An organization disclosing its own findings is a primary source for *what it found* but an interested party on *how much it matters*. A platform is evidence for *what it has deployed* but an interested party when promoting it. Then settle the **gap target**, meaning what to search for missing evidence about (DR-23), plus the report section where gap findings appear.
- **Dimensions** (Report shape, Evidence balance): how many (default 5), and the minimum instances per dimension (default ≥3). Map them to the report sections. Sections that only synthesize, like Summary, Recap, Recommendation, and Sources, need no dimension of their own.
- **Banned sources**, *needs the user's answer* (Scope, Claim-source map): lead with what is allowed — the claim-source map and an allow-list of source types usually do the work, because anything outside the list supports a claim only alongside a permitted source. Ban only specific sites, by exact domain. If the user names categories ("content farms"), explain that the allow-list already covers them and that category bans over-flag (S-15). *Ask every run.*
- **Banned-source claims**, *needs the user's answer* (Banned sources): when a claim rests on a banned source, does the audit (a) keep it and append `[re-source: banned source]`, or (b) delete it? *Ask every run.*
- **Interested-party-only claims**, *needs the user's answer* (Evidence balance): when a claim rests only on an interested party, does the audit (a) keep it as an attributed claim and append `[re-source: interested-party only]`, or (b) delete it? *Ask every run.*
- **Citations**: hooks plus the source-list linking step (the default; L-1), or native citations only.
- **Register** (Purpose): a sample paragraph from the user, or a domain-neutral one you draft. If the user's sample is about their own topic, rewrite its subject matter into a neutral one while keeping the voice (S-20). Hedging scope (default: forward-looking claims only).
- **Audit specifics** (Report shape): a hard replacement list for jargon, the sparse-corpus threshold (default: 3 distinct sources), and anything the user wants moved earlier in A-11's fixed order.

**Done when** every decision has a settled answer or an explicitly accepted default, and the user confirms the brief, a compact restatement of every decision. Draft nothing before they confirm.

## Step 2 — Draft

Read `references/shared.md` first, then `references/mode-breaking.md` if the brief selected breaking mode. Then draft in pipeline order:

1. Deep Research prompt: `references/deep-research.md`
2. Report prompt and trigger: `references/report.md`
3. Audit prompt and trigger: `references/audit.md`
4. Source-list trigger: shared.md § Linking
5. Breaking mode only: the update set, mode-breaking.md § Update set

Each reference ends with a skeleton and a **Before delivering** checklist. Fill the skeleton from the brief, adapting it rather than copying it literally (S-19). To see what a finished set looks like, read `references/example.md`. Treat it as an illustration of shape only; never reuse its topic content.

**Done when** every item on each Before delivering checklist passes. Under Flags, mention a skipped rule only if skipping it changed what a prompt says.

## Step 3 — Cross-check the contracts

Walk the contracts table row by row against the three drafts and fix every mismatch. Coverage, hook format, section names, banned list, claim-source map, vendor policy, label scope, tone example, hedging block, reader definition, and vocabulary must each agree across the prompts that share them. Diff the verbatim blocks with a script when a shell is available. Then check the layout: every prompt has its trigger directly beneath it, and each audit sits directly after its own report.

## Step 4 — Deliver

Lay the deliverable out in the order the user will run it (S-9). The user works top to bottom, and anything out of order gets run out of order.

1. **Brief**: the settled decisions.
2. **Runbook**: shared.md § Session runbook, filled in for this topic, with the character count of each Configure Chat prompt (limit 10,000; shared.md § Surfaces).
3. **Research prompts**, one block per research run, each naming its notebook. Web: paste into Sources → Deep Research. Corpus: paste into Configure Chat, then send **Trigger 1** in the chat box.
4. **One block per report**, in run order, each holding: its report prompt → its report trigger → its audit prompt → its audit trigger → its source-list trigger. Every prompt is followed immediately by its own trigger, even when two reports' triggers are identical. Triggers name the report they act on.
5. **Recovery trigger**: for auditing a draft that was saved as a note instead of sitting directly above in the chat (shared.md § Recovery).
6. **Breaking mode only — the update set**, in its own block.
7. **Flags**: unconfirmed proposals; every rule marked *Disputed* that the prompts rely on (D-1), with its failure modes; skips that changed content; and symptoms to watch for (shared.md § Symptom table).

Put each prompt and each trigger in its own fenced block. Use a four-backtick fence (````) when the content itself contains triple backticks, as the audit trigger does. When the deliverable is long, write it to a file in the current folder, give its path, and keep the reply to a summary, but put the very next trigger the user needs in the reply as well.

**After the run** the user pastes the audited report and the source-list table back. Write each to a file exactly as pasted (keep any ``` wrapper), run the script in this skill's folder with `python3 -I <this skill's folder>/scripts/resolve_hooks.py REPORT TABLE OUT` (L-1), and check the rows it lists. Write the linked report in the current folder and give its path. Do not link by reading and retyping: the script is what keeps URLs from being invented. If Python isn't available, say so, and return the report with its plain hooks plus the URL table. The runbook tells the user what to send (shared.md § Session runbook, step 10).

## Sharpen mode

Use sharpen mode when the user brings an existing prompt, a bad output, or a symptom.

1. Ask for what's missing: what went wrong and which prompt produced it. If one of the three prompts doesn't exist yet, run Step 1 for the decisions it needs.
2. Diagnose against shared.md § Symptom table and cite rule IDs.
3. **Fix the prompt where the failure starts.** An omission in the audited report means fixing the report prompt (A-5). A starved section means adding a dimension (DR-16).
4. Return all three prompts: patched, newly drafted, or marked `unchanged`. Add a change list mapped to rule IDs, and rerun the contracts check.

Patch rather than rewrite. That keeps the behavior that already works and makes the cause of any new failure traceable.

When news overtakes a finished run, decide between an update run (mode-breaking.md § Update set) and a restart. Restart when the change alters the brief itself (new risk, new scope, new section structure). Run an update when it only adds or changes findings.

## Light setting

For results only the user will read. Deliver the research prompt and the report prompt with its trigger, skip the audit, change the report's title line to end with "(unaudited)", and keep the hooks and the source-list step (linking is cheap and still useful). Say in the brief that unaudited reports keep first-pass errors: unverified figures, missed tags, and citations to secondary summaries. If the user later wants to share it, run the audit on the saved draft with the recovery trigger.
