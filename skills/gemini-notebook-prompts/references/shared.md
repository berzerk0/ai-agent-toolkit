# Shared rules — delivery, prompt writing, output quality

Rules here apply to more than one prompt. The **Applies** tag names which prompts each rule covers. Rules marked *Disputed* rest on the author's testing, and independent reviews have contested them. When a prompt relies on one, list it in the delivery flags along with its failure modes.

## Contents
- Surfaces
- Session runbook
- Linking (L-1, L-2)
- Recovery
- Delivery & architecture (S-1 to S-12)
- Prompt writing (S-13 to S-19)
- Output quality (S-20 to S-27)
- Disputed approaches (D-1)
- What didn't work (W-1 to W-6)
- Symptom table

Each rule family is numbered in order with no gaps. When a rule is retired or added, renumber its family and update every reference in the same edit.

---

## Surfaces

NotebookLM was renamed **Gemini Notebook** on July 16, 2026. It is the same product, and old links redirect. Users may use either name. Facts below were verified 2026-12-01 against official Google pages. The UI changes often, so if a label in the user's screen differs, go with the user's.

| Surface | Where | Limit / behavior | Confidence |
|---|---|---|---|
| **Deep Research** | Sources panel → enter question → toggle *Web* + *Deep Research* → search. Runs in background (minutes). | Documented as **web only**. *Fast Research* is the quick variant and can also search Drive. No documented prompt-length limit. | high (location, web), low (no limit found) |
| **Deep Research output** | A source-grounded report plus a list of cited and uncited sources. The user ticks which to import on the results screen. Import the Deep Research report too, but leave it **unticked** for the report, audit and source-list steps (S-12). | Cancelling or minimizing before importing discards everything not imported. Imports can be partial when the notebook hits its source limit. The import screen does **not** remove sources already in the notebook; duplicates must be unticked by hand (S-8). | high (help page + user-observed, 2026-12) |
| **Newest pages** | — | Pages published in the last few days may not show up in a Deep Research run yet. Add them by hand as URL sources. | medium (observed once) |
| **Source URLs in chat** | Asking chat for a table of sources and their URLs. | A short, dedicated request returned correct URLs for every cited source; the same lookup buried in a full audit returned none (L-1, W-6). | medium (one run, 2026-12) |
| **Source labels** | Sources panel groups sources under labels. | Automatic labels group by **topic**, not by which research run imported them. There is no way to tag a run's sources after the fact (S-8). | medium (user-observed) |
| **Removing sources** | Sources panel → source menu → Remove. | No undo. Copy the notebook first if unsure. | medium |
| **Copy notebook** | Notebook menu. | Copies all sources and studio items (added 2026-08). | high |
| **Configure Chat** (custom instructions) | Chat panel → *Configure Chat* → style *Custom* (also: Default, Learning Guide) + response length → Save. | **10,000 characters** max. Report and audit prompts must each fit. | high |
| **Chat box** | Chat input. | No documented limit. Use it for short triggers only (S-1). | — |
| **Citations** | Inline numbered citations with hover preview. | No documented way to turn them off; treat as always on (R-2). | medium |
| **Source selection** | Checkboxes in the Sources panel choose which sources chat uses. | Whether the selection persists after deleting chat history is undocumented; S-5 assumes it does, so reset manually. | high (selection), low (persistence) |
| **Sources per notebook** | — | 50 (no AI plan), 100 (AI Plus), 300 (AI Pro), 500–600 (AI Ultra). Each source up to 500,000 words or 200 MB. | high |

**Corpus mode:** Deep Research doesn't run over uploaded sources. Corpus research is a Configure Chat prompt plus a chat trigger, run over the documents selected in the notebook, and its output is saved as research notes (deep-research.md § Corpus mode). Saving a chat response as a note and converting the note into a source are features not verified against current docs (medium confidence). Notes feed chat only when they're selected, so converting the note to a source is the safer route.

**Length check:** count the characters in each Configure Chat prompt before delivering (`wc -c` or `len()` if a shell is available) and report the method. Without a shell, counts are estimates: aim for 9,000 or less to leave a margin, say the count is approximate, and copy contract blocks by pasting one source text rather than retyping. If a prompt is over the limit, densify it (A-2) before you cut any rule.

Sources: [NotebookLM is now Gemini Notebook](https://blog.google/innovation-and-ai/products/gemini-notebook/notebooklm-gemini-notebook/) (2026-07-16); [Deep Research launch](https://blog.google/technology/google-labs/notebooklm-deep-research-file-types/) (2025-11-13); [Gemini Notebook help: sources](https://support.google.com/gemininotebook/answer/16215270); [Gemini Notebook help: chat](https://support.google.com/gemininotebook/answer/16179559); [Upgrade / limits](https://support.google.com/notebooklm/answer/16213268).

---

## Session runbook

Fill in this runbook for the user's topic and deliver it with the prompts.

```
Setup
0. One notebook per research run (S-8). Add any hand-picked starting sources by URL.

Research phase — web
1. Sources → Deep Research (Web) → paste the research prompt. On the results screen, tick the sources to import (cited ones first) plus the Deep Research report, and import before leaving the screen. Untick the Deep Research report in the Sources panel afterward (S-12).

Research phase — corpus
1a. Sources panel: check only this topic's documents.
1b. Configure Chat → paste the CORPUS RESEARCH prompt → Save.
1c. Chat box: submit Trigger 1. Save the response as a note, then convert the note to a source.
1d. Delete chat history (the report starts clean). Configure Chat → clear it.

Test run (S-10)
2. Run steps 3–9 once with one line added to the report trigger and to the audit trigger: "Test run: the complete section list is Summary, [one evidence section] and Sources." Check: hooks present, tags applied, Sources last, URL table returned. Then delete chat history and run for real, without that line.

Report phase
3. Configure Chat → paste REPORT prompt → Save.
4. Source panel: check only this report's sources (S-6). Leave the Deep Research report, saved notes and earlier drafts unchecked (S-12).
5. Chat box: submit report trigger. First-pass draft generated.

Audit phase (immediately after its own report — S-9)
6. Configure Chat → clear it → paste AUDIT prompt → Save.
7. Leave chat history intact — the audit reads the draft from it (S-4).
8. Chat box: submit audit trigger. Save as a note named "[Report name] — YYYY-MM-DD (audited)" (S-11).

Linking phase (L-1)
9. Configure Chat → clear it → Save. Keep chat history. Submit the source-list trigger.
10. Send your agent: "Link this report: [paste the audited report, including its ``` wrapper] / Source table: [paste the table]". Your agent links the hooks with a script and gives you a file. Rows it lists as "not found" stay as plain hooks; ask chat about those rows again if they matter.

Reset
11. Reset source checkboxes for the next report (S-5).
12. Delete chat history. Configure Chat → clear it. Next report (S-3).
```

---

## Linking

**L-1. Add URLs in a separate step, from a source table, with a script.** *Applies: report, audit, linking*
The audit keeps hooks exactly as written. After the audit, with Configure Chat cleared, a short trigger asks for a table of every cited source and its URL. The user pastes the audited report and the table back to you, and you run `scripts/resolve_hooks.py` from this skill's folder (command in SKILL.md, Step 4) to swap each hook for a link and rebuild `[Sources]`. The lookup succeeds as a small dedicated task where it failed inside the full audit (W-6), and a script can't invent or mistype a URL.
*Source-list trigger* (chat box):
```text
For each citation in the Sources section of the report directly above, find the matching notebook source and give its exact URL as shown in that source. Output a table: Citation | Source title | URL. Write "not found" instead of guessing.
```

**L-2. Check the table before trusting it.** *Applies: linking*
The script prints rows to check by hand: hooks with no URL, rows whose title or URL doesn't mention the cited publisher, and table rows never cited. A title naming a *different* document than the hook (e.g. a vendor guide listed against an agency hook) usually means the claim was read in a secondary summary and the primary URL was filled in afterward. Open a sample of those links, and tell the user the claim may still rest on the summary (S-26).

---

## Recovery

When the draft to audit is no longer directly above in the chat (it was saved as a note, or several drafts sit in one chat):
1. Delete chat history. Load the audit prompt. Check only this report's research sources; leave the saved draft note unchecked and unconverted, or the audit will verify the draft against itself.
2. Send the recovery trigger with the full draft pasted after `DRAFT:`. If the output stops before `[Sources]`, the paste was too long: audit it in two halves.
````text
Audit and output the fully corrected [Report name] report from the draft pasted below using my active custom instructions. Treat the pasted draft as the chat history draft. The entire report should be plaintext markdown, beginning with ``` and ending with ```.

DRAFT:
[paste the full draft here]
````

---

## Delivery & architecture

**S-1. Use Configure Chat for complex prompts and the chat box for triggers only.** *Applies: report, audit*
Configure Chat (the custom-instructions field; see § Surfaces) gets higher system-level priority than the chat input box, and it persists across every turn in the session. Long or complex prompts submitted in the chat box drift and execute unreliably.
*E.g. Report prompt (5,000+ chars) → Configure Chat. Chat box trigger → "Generate the report using my active custom instructions for TARGET TOPIC: [Name]"*

**S-2. Identify the delivery mechanism before optimizing prompt length.** *Applies: report, audit*
Gemini Notebook has two instruction surfaces that behave differently, so trimming a prompt for the wrong one wastes effort.
*E.g. Test Configure Chat and the chat input box ("Ask questions or create something") separately early in development. A failure in the chat box is typically instruction drift, not a hard length limit.*

**S-3. One topic per session.** *Applies: all*
When several topics share a session, context accumulates and bleeds from one report into the next. Give each topic a clean session.
*E.g. After saving the corrected output: Delete Chat History → reload the report prompt into Configure Chat → run the next topic.*

**S-4. Clear Configure Chat between the report and audit steps, but don't delete the chat history.** *Applies: report → audit handoff*
These are two separate actions with opposite effects. Clearing Configure Chat removes the active instruction set. Deleting the chat history removes the draft the audit needs to read.
*E.g. After report generation: open Configure Chat → clear the field → paste the audit prompt → Save. Leave the Chat History timeline intact. Submit the audit trigger.*

**S-5. Reset source checkbox selections between sessions.** *Applies: all*
Deleting the chat history leaves the manual source checkbox selections in place. Unreset checkboxes contaminate the next topic.
*E.g. After saving the corrected output, reset the source panel checkboxes for the next topic before you delete the chat history and reload the report prompt.*

**S-6. Manually deselect irrelevant sources before generation.** *Applies: report, audit*
Prompt constraints alone don't reliably keep the model away from sources unrelated to the topic. Unchecking sources in the sidebar is the most reliable method, though it takes manual effort every session.
*E.g. Before generating a report on Topic A, uncheck the sources uploaded for Topics B and C, then re-check them after the session.*

**S-7. Keep every rule in Configure Chat at generation time; don't rely on session memory.** *Applies: report, audit*
Gemini Notebook keeps the chat history across turns, but complex rules drift under the pressure of injected corpus text.
*E.g. A two-turn approach (rules in turn 1, template in turn 2) was tested and abandoned because the rules dropped before generation finished. See W-1.*

**S-8. One notebook per research run.** *Applies: all*
Sources can't be grouped by run after import, automatic labels group by topic, and the import screen doesn't remove duplicates. A second run into the same notebook means unticking duplicates by hand and loses the ability to scope a report to one run's sources. Give each run its own notebook. Within a notebook, keep duplicates down with date windows that don't overlap earlier runs and by importing cited sources only.
*E.g. An overview run and a hands-on run on the same subject → two notebooks, one report each.*

**S-9. Deliver in run order, with every trigger under its own prompt.** *Applies: delivery*
The audit trigger reads "the draft generated directly above", so each audit must run straight after its own report. A deliverable that lists all report prompts and then all audit prompts gets run in that order, and the audits then read the wrong draft. Repeat a trigger under each prompt that uses it, and name the report in it.
*E.g. Report 1 → trigger → audit 1 → trigger → source list → Report 2 → …; never Report 1, Report 2, audit 1, audit 2.*

**S-10. Test on one section before the full run.** *Applies: delivery*
Gemini Notebook changes without notice, and a full run takes long enough that a broken step costs hours. A test run limited to the Summary, one evidence section and Sources exercises every contract (hooks, tags, labels, fences, source table) in minutes. Give the audit trigger the same section list, or the audit will treat the other sections as missing.

**S-11. Name reports descriptively, and date saved copies.** *Applies: delivery*
"Report A" means nothing a week later and invites mixing drafts up. Use the subject and the report's job, and add the date and stage to saved copies: "[Name] — YYYY-MM-DD (draft | audited | linked)". Breaking mode's update set relies on the dates.

**S-12. Keep the Deep Research report unticked while reports are written.** *Applies: report, audit, linking*
The Deep Research report is itself a secondary summary of everything it found, including sources that were never imported. When it's ticked, the report takes claims from the summary instead of the originals, cites sources the notebook doesn't hold, and the audit and the source table can't check them; as the longest document it also dominates retrieval. Import it for the user's own reading, and tick it only for ad-hoc questions. The cost: a finding whose only good source imported badly (a scanned PDF) disappears, and its section may come back "Insufficient current evidence", which is the honest result.

---

## Prompt writing

**S-13. Replace negative constraints with positive behavioral direction.** *Applies: all*
Gemini follows instructions about what to do more reliably than instructions about what not to do. Under dense corpus load, negative constraints ("do not restate here", "never use X") fail reliably. Exception: a hard guardrail that has no positive phrasing. Even then, pair it with the target behavior. Approved guardrails in the skeletons: "do not add, combine, or omit" (DR-4), "No commentary, logs, or pre-report blocks" (audit S-18), "never to add content" (A-1), and "never flag or downgrade them" (S-15).
*E.g. Report: "Do not open the first paragraph with a summary statement" → "Open the first paragraph with market adoption metrics, deployment rates, or historical baselines." Deep Research: "Reject all data predating 2024" → "Extract data exclusively from January 1, 2024 onward."*

**S-14. Consolidate each behavioral rule into one authoritative location, and scope each repeated output element to one section.** *Applies: all*
Repeating a rule or structural element across several sections creates competing instructions, and the model follows whichever instance is most recent or most salient. Define a rule once and reference it downstream.
*E.g. A formatting rule defined in four places gets applied inconsistently. Fix: define it once at the top and reference it downstream with "apply as defined in Rule N." A status label defined in the summary shouldn't be restated word for word in the analysis paragraphs or the recap.* For taxonomy-driven reports, see report.md § Taxonomy-driven reports.

**S-15. Use exact literal matches for banned-source rules.** *Applies: report, audit (identical list in both)*
Banning a semantic category makes the model over-generalize: it flags legitimate sources that happen to fit the category description. Name exact sources, and explicitly authorize any legitimate source that risks being caught.
*E.g. "Banned sources (exact matches only): [list]. Valid sources including [named legitimate vendors] are fully permitted — never flag or downgrade them."* Use this one sentence, verbatim, in both prompts.

**S-16. Turn the role identity into the prompt's opening statement.** *Applies: report, audit*
Style instructions given as a property list ("active voice, no pronouns") are followed less reliably than a role statement at the top of the prompt, which anchors everything generated after it.
*E.g. Property list → "Write as a [role] producing a [document type] for [audience]. Active voice, no first-person pronouns, prose outside structured fields."*

**S-17. Separate prompt sections with short tag-style delimiters.** *Applies: report, audit*
Visual boundaries between instruction blocks reduce attention bleed between sections, especially under a heavy correction load. Formal XML compliance isn't required; the model recognizes simple bracket-style delimiters.
*E.g. Use `<PERSONA>`, `<RULES>`, `<OUTPUT>`, `<PARAMETERS>`, `<CONSTRAINTS>` rather than long descriptive headers. Keep the identifiers short. Nest at most two levels; flatten anything deeper into sequential blocks.*

**S-18. Require raw plaintext markdown output explicitly.** *Applies: report, audit* — *Disputed (D-1)*
Without an explicit instruction, Gemini Notebook may apply default formatting that varies by context. Stating "raw plaintext" keeps the style consistent and makes downstream handling predictable.
*E.g. Report: "Output: Raw plaintext markdown only. All citations and links must appear as plaintext markdown syntax." Audit, at the top: "Output ONLY the fully corrected report as raw plaintext markdown. No commentary, logs, or pre-report blocks."*

**S-19. Prefer principles over rigid syntax templates.** *Applies: all*
Gemini Notebook silently updates its underlying models. Highly specific structural templates (exact sentence patterns, hard formatting constraints) are fragile and may break after a backend update.
*E.g. Prefer "open with market data" over "open with exactly one sentence containing a percentage figure." The principle survives model updates; the rigid syntax may not.*

---

## Output quality

**S-20. Give each prompt its own tone example.** *Applies: report, audit (same example in both when the register is the same)*
Style instructions alone produce an inconsistent register, and a concrete example paragraph anchors the target tone more reliably than any list of style properties. The audit corrects register as well as structure. If the example lives only in the report prompt, the audit generates without a register anchor. Use a domain-neutral example so the model doesn't pattern-match on the task content.
*E.g. Include a 4–5 sentence paragraph in the target register (internal memo, plain language, active voice). In the report prompt, place it before the structural instructions; in the audit prompt, before the parameter list.*

**S-21. Use plain causal-language templates for key output fields.** *Applies: report (audit enforces)*
"Key fields" means the fields a reader acts on: assessment, recommendation, classification. High-stakes output fields slip into robotic or formulaic phrasing unless the prompt supplies an explicit sentence template. Give the template, not just the constraint.
*E.g. Instead of "state the primary reason," provide: "[Subject] because [specific reason from sources]."*

**S-22. Give bad/good contrast pairs for high-risk phrasing.** *Applies: report, audit*
A single positive example leaves the failure mode undefined. Contrast pairs make the boundary explicit. In the audit, target the patterns that have shown up repeatedly in live output.
*E.g. Wrong: "Product X falls into Category A due to the primary categorical driver being Factor Y." Right: "Product X requires manual oversight because automated tools cannot process its proprietary file format without prior human configuration."*

**S-23. Scope hedging to forward-looking claims only, in one block.** *Applies: report, audit (identical block in both)*
A global hedging instruction over-hedges, qualifying factual, cited claims for no reason. Hedging rules scattered across sections or audit parameters are enforced unevenly. Write one authoritative block near the top and remove hedging mentions everywhere else.
*E.g. "Prepend epistemic qualifiers strictly to forward-looking projections and future-state claims. State historical facts, raw metrics, and current-state assessments directly."*
The hedging sentence is identical in both prompts. The audit alone appends one more clause after it: "Exception: sparse-corpus caveat (Sparse corpus parameter)." When A-6's threshold fires, the audit appends a caveat line and leaves sentence-level hedging unchanged.

**S-24. Require every exception clause to cite source-documented evidence.** *Applies: report (audit verifies)*
Open-ended exception instructions make the model invent analytical labels instead of reporting grounded observations. Require each exception or qualifier to reference a specific capability, barrier, or finding named in the source corpus.
*E.g. "Exception clause must reference a specific finding named in the source corpus — not an analytical category. If the finding uses technical terminology, define it inline in parentheses."*

**S-25. Define technical terms inline on first use.** *Applies: report, audit (same reader definition in both)*
Domain terminology (acronyms, product names, regulatory frameworks) is opaque to readers outside the field. The Purpose answer sets *the reader*. Name it in the rule, e.g. "a school-board member with no engineering background". Keep the general wording ("any technical term, acronym, or domain-specific phrase") and let the named reader decide which terms qualify. Narrowing to one term class, such as "engineering terms", lets other jargon through. A general inline-definition instruction catches every term without needing a denylist. The audit needs the instruction too, because it may introduce or preserve source terminology.
*E.g. "Any technical term, acronym, or domain-specific phrase unrecognizable to [reader] → define inline in parentheses on first use. Shorthand permitted after definition."*

**S-26. Match each kind of claim to the source it needs.** *Applies: research, report, audit*
An allow-list of source *types* lets in secondary summaries of primary material: a vendor blog summarizing a regulator's rules counts as an allowed "vendor blog". Put the claim-source map from the brief into the Sources line, have the research prompt record the original whenever a secondary source summarizes it, and tag claims that rest only on a summary `[secondary only]` rather than deleting them, so the reader can see what to check.
*E.g. Sources line: "Requirements and deadlines cite the issuing body's own publication; when the only source is a third-party summary, keep the claim and its hook and append [secondary only] after the hook." Research rule: "When a secondary source summarizes an official requirement, locate and record the official document itself."*

**S-27. Split self-reporting sources by what they report.** *Applies: research, report, audit*
An organization reporting on itself is the only first-hand source for some facts and an interested party for others. Write the split into the Sources line rather than banning or trusting the organization wholesale.
*E.g. "A company's report of what it has deployed counts as evidence; its claims about its own products' benefits appear only as attributed claims. An organization disclosing its own findings is primary for what it found; its judgment of how serious they are needs an independent source."*

---

## Disputed approaches

The author's testing supports these approaches, but independent reviews have contested them. When a prompt relies on one, list it under Flags along with its failure modes.

**D-1. Explicit raw-plaintext instruction (S-18).** Independent Gemini sessions argue that the model always receives raw markdown tokens regardless of how the UI renders them, so the instruction does nothing for data integrity. The author found it produced more reliable citation output. Keep it as a stylistic anchor.

---

## What didn't work

Avoid these techniques; each was tested and abandoned.

**W-1. Two-turn instruction loading.** Rules went in turn 1 and the output template in turn 2, as a workaround for the chat-box length limit. Session memory held across turns, but under corpus injection the model deprioritized the turn 1 rules before generation finished. Abandoned in favor of Configure Chat.
*Verdict: unreliable for multi-rule prompts; viable only for very simple rule sets.*

**W-2. Verification scaffold.** A pre-report output block required the model to verify coverage of key structural elements before generating. It added overhead and was frequently ignored or completed superficially.
*Verdict: a surface-level check that doesn't prevent the underlying failure. Fix the instruction, not the verification.*

**W-3. Escaped link syntax.** Backslash-escaping URL parentheses (`\(URL\)`) to stop the UI rendering links as hyperlinks corrupted valid URLs. The rendering is UI-only and doesn't affect downstream plaintext.
*Verdict: breaks more than it fixes. Use standard unescaped markdown.*

**W-4. Sentence-count enforcement.** Hard limits like "exactly 4–5 sentences" per paragraph were followed inconsistently across many prompt versions. The model generates token by token and can't keep a running sentence count during complex synthesis, let alone while correcting prose, citations, structure, and tone in a single pass.
*Verdict: not enforceable at generation time. Use as soft audit guidance only.*

**W-5. Bibliography extraction from inline citations only, without URL lookup.** *(audit)* An earlier audit built the bibliography from the finalized inline citations without using session context for URLs, so placeholder URLs ("URL", "Markdown", "PDF") passed through unchanged. Two separate jobs are needed: take the bibliography source list from the inline citations, and take the actual URLs from session context using Author/Date as the lookup key.
*Verdict: extracting from the draft alone fails when the report emits citation hooks. Resolving URLs requires access to session context.*

**W-6. URL resolution inside the audit** (formerly the default). *(audit)* With the draft, the corpus and a full correction load in play, the audit left all 34 hooks unresolved and the Sources list without URLs; the code-block wrapper was also dropped. Earlier independent reviews had already rated it fragile: Gemini Notebook retrieves similar chunks rather than looking up exact metadata. The same lookup as its own short request (L-1) returned all 34.
*Verdict: too much for one pass. Keep hooks through the audit and link in a separate step.*

---

## Symptom table

Use for sharpen mode and the delivery flags.

| Symptom | Likely cause | Fix |
|---|---|---|
| Rules ignored or drifting mid-report | Prompt in chat box, or split across turns | S-1, S-7, W-1 |
| Off-topic sources cited | Checkboxes not reset / not deselected | S-5, S-6 |
| Legitimate sources flagged or dropped | Category-style banned list | S-15 |
| Same label or sentence repeated everywhere | Rule defined in several places; taxonomy report | S-14, R-T1, R-T2, A-7, A-T1 |
| Robotic phrasing in key fields | No causal template or contrast pair | S-21, S-22 |
| Everything hedged | Global hedging instruction | S-23 |
| Invented analytical exception labels | Ungrounded exception clause | S-24, A-T2 |
| Audit output repeats the draft unchanged | Context saturation / structural anchoring | A-2, A-11, A-4 |
| Audit preserves first-pass hallucinations | Attention anchored to chat history | A-10 |
| Structural rewrites fail in audit | Single-pass load too high | A-3, A-4; fix in report prompt |
| Required section missing after audit | Report prompt dropped it | A-5 → fix report prompt |
| Source-count threshold applied inconsistently | Model counting mid-generation | R-4; move to audit (A-6) |
| Custom citations garbled or duplicated | Native citation collision | R-2 |
| URLs missing or wrong | URL lookup left inside the audit | L-1, W-6 |
| Placeholder URLs in bibliography | Draft-only extraction | L-1, W-5 |
| URL table lists a different document than the hook | Claim read in a secondary summary, often the Deep Research report | L-2, S-26, S-12 |
| Report cites sources that aren't in the notebook | Deep Research report ticked | S-12 |
| Official requirements cited to vendor or consultancy pages | Source-type allow-list, no claim-source map | S-26 |
| Audit corrects the wrong draft, or has no draft | Prompts delivered out of run order | S-9, § Recovery |
| Can't scope a report to one run's sources | Several runs in one notebook | S-8 |
| Many duplicates after a second research run | Overlapping runs in one notebook | S-8 |
| Estimates or guesses stated as fact on a fast-moving topic | No stage labels / mixed evidence status | mode-breaking.md B-2, B-3 |
| Report misses news from the last few days | Deep Research lag on new pages | Surfaces § Newest pages; mode-breaking.md B-4 |
| Citations name "Research Notes" or "Markdown" | Container cited, not publisher | R-3 |
| Search stops early in a dimension | Dimension feels "satisfied" | DR-12, DR-13 |
| Academic papers instead of real-world evidence | Academic phrasing | DR-11, DR-20 |
| One topic eats the search budget | Unbounded sub-query branching | DR-8 |
| Short corpus documents ignored | Token gravity of large documents | DR-9 |
| Report section has no evidence | No matching dimension | DR-16 |
| Dimensions added, merged, or dropped | Count stated once and decayed | DR-4 |
| Old sources dominate | No recency bias / no current date | DR-3, DR-5 |
