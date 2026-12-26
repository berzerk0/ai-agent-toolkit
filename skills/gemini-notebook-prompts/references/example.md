# Worked example — illustration only

This example shows the shape of a finished set for one simple brief: web mode, stable subject, no taxonomy. Where it differs from a rule, follow the rule. **It is not research.** The topic, scope, and answers are invented to show shape. Never reuse its content, dimensions, or source names in a real run; build each run from that run's brief.

---

## Brief (after the interview)

- **Purpose:** an adoption-decision memo for a small-firm managing partner who has no AI background. Define AI terms inline; leave legal terms undefined.
- **Scope:** US firms with 1–20 lawyers. "AI contract-review tool" means software that reviews, redlines, or extracts terms from contracts. General chatbots count only when they're used specifically for contract review.
- **Topics:** one topic. **Mode:** web. **Starting material:** none.
- **Window:** Jan 1, 2024 onward, prioritizing Dec 2025–Dec 2026. Today is Dec 1, 2026.
- **Report shape:** Summary · Adoption Landscape · Benefits and Costs · Barriers and Risk · Vendor Claims vs Evidence (also reports gap findings) · Assessment · Recap · Sources. No taxonomy.
- **Claim-source map:** ethics requirements → the issuing bar's own opinion; survey figures → the survey's publisher. Summaries only → `[secondary only]`.
- **Interested parties:** AI contract-review vendors. **Gap target:** capabilities marketed to small firms with no independent evaluation.
- **Dimensions:** 5 dimensions, each needing at least 3 instances. Summary, Assessment, Recap, and Sources only synthesize, so they need no dimension.
- **Banned sources:** none. **Banned-source claims:** not applicable (empty list). **Interested-party-only claims:** keep them as attributed claims and append `[re-source: interested-party only]`.
- **Citations:** hooks kept through the audit, then linked from the source-list table by script (L-1).
- **Audit:** replacement list "leverage → use; utilize → use; robust → reliable". Sparse threshold: 3.

---

## Prompt 1 — Deep Research

```text
Current date: December 1, 2026.
Research adoption of AI contract-review tools by US law firms of 1–20 lawyers, for a managing partner deciding whether to adopt, across exactly 5 research dimensions.

Temporal window: Extract data exclusively from January 1, 2024 onward. Prioritize sources from December 2025–December 2026.

Execution Rules (apply to every dimension):
- Before each query, list URLs already imported and exclude them from this search.
- Limit sub-query branching to max 3 layers per search angle.
- For every source, record publisher, named author (if any), full URL, publication date including month, and an exact 10–15 word verbatim sentence anchor.
- For every primary claim, find a secondary unrelated source that confirms, refines, or challenges it.
- When a secondary source summarizes an ethics opinion or a survey, locate and record that original document itself.
- Treat all vendor claims as idealized baselines across all dimensions.
- Count an instance as independent only when it comes from a separate publisher.
- When a dimension yields fewer instances than its floor, report what was found, list queries attempted, and state: "No empirical data present in current web window".

Research Dimensions (5 total — do not add, combine, or omit):
1. Locate at least 3 independent instances of small-firm adoption rates and usage patterns for AI contract review: bar-association technology surveys, legal-industry trend reports, state bar member polls, practice-management usage data.
2. Locate at least 3 independent instances of documented time and cost savings vs. manual review baselines, and of review errors, missed clauses, or invented terms requiring lawyer cleanup: firm case studies, practitioner post-mortems, CLE materials, legal-press reporting.
3. Locate at least 3 independent instances of small-firm adoption barriers — pricing, confidentiality and data-retention terms, ethics-rule compliance, malpractice exposure: state and national bar ethics opinions, malpractice-insurer risk advisories, vendor terms-of-service pages.
4. Locate at least 3 independent instances of conflicting vendor accuracy or time-savings claims vs. independent evaluations: third-party legal-AI benchmark reports, bar-sponsored tool comparisons, stress-test failures, edge-case results.
5. Contract-review capabilities marketed to small firms with zero independent evaluation: list each as "undocumented by third parties", with queries attempted.
```

---

## Prompt 2 — Report (Configure Chat)

```text
<PERSONA>
Write as a legal-operations analyst producing an adoption-decision memo for the managing partner of a US law firm with 1–20 lawyers. Active voice, no first-person pronouns, prose outside structured fields.
</PERSONA>

<TONE>
Match the register of this example. Its subject matter is unrelated; copy the voice, not the content.
The warehouse moved to two shifts in March because orders outgrew the single crew. Overtime fell by a third within six weeks. Picking errors rose briefly while new staff learned the layout, then returned to the old rate. The change costs more in supervision, but it removed the Friday backlog entirely.
</TONE>

<RULES>
1. Sources: Banned sources (exact matches only): none. Valid sources including all others are fully permitted — never flag or downgrade them. Vendor claims appear only as attributed claims contrasted with independent evidence, never as proof. Ethics requirements cite the issuing bar's own opinion; survey figures cite the survey's publisher; when the only source is a third-party summary, keep the claim and its hook and append [secondary only] after the hook.
2. Citations: After each sourced claim, write one hook per source, separated by semicolons: [Publisher/Author (YYYY-MM)], e.g. [Thomson Reuters/Jane Doe (2025-10)], or [Clio (2025-10)] when no author is named. When a finding comes from a research note, cite the original primary publisher named next to that finding; attribute nothing to container file names.
3. Hedging: Prepend epistemic qualifiers strictly to forward-looking projections and future-state claims. State historical facts, raw metrics, and current-state assessments directly.
4. Terms: Define any technical term, acronym, or domain-specific phrase unrecognizable to a managing partner with no AI background inline in parentheses on first use. Shorthand permitted after definition.
5. Exceptions: Every exception or qualifier references a specific finding named in the source corpus, with technical terms defined inline.
</RULES>

<OUTPUT>
Raw plaintext markdown only. All citations and links appear as plaintext markdown syntax.
Title line: "# Contract-Review Adoption Memo"

## Summary
State the adoption level, the main benefit, and the main risk.

## Adoption Landscape
Open with adoption rates and survey figures for firms of this size.

## Benefits and Costs
Open with measured time or cost changes against manual review; then cleanup and error costs.

## Barriers and Risk
Open with ethics-opinion and insurer findings; then pricing and data terms.

## Vendor Claims vs Evidence
Pair each vendor claim with the independent result that confirms, refines, or contradicts it. Close with capabilities that have no independent evaluation, listed as "undocumented by third parties".

## Assessment
State the recommendation as: "[Firm profile] should [adopt / pilot / wait] because [specific reason from sources]."

## Recap
Paraphrase the assessment in plain causal language.

## Sources
List each cited source once, by its hook.
</OUTPUT>

<EXAMPLES>
Wrong: "Adoption is driven by efficiency-related value drivers across the segment."
Right: "Firms of this size piloted the tools because a single associate handles most contract intake and review backlogs delayed closings."
</EXAMPLES>
```

**Trigger 2**
```text
Generate the report using my active custom instructions for TARGET TOPIC: AI contract-review adoption in small US law firms
```

---

## Prompt 3 — Audit (Configure Chat, after clearing)

```text
Output ONLY the fully corrected report as raw plaintext markdown. No commentary, logs, or pre-report blocks.

<PERSONA>
Write as a legal-operations analyst correcting an adoption-decision memo for the managing partner of a US law firm with 1–20 lawyers. Active voice, no first-person pronouns.
</PERSONA>

<TONE>
Match the register of this example. Its subject matter is unrelated; copy the voice, not the content.
The warehouse moved to two shifts in March because orders outgrew the single crew. Overtime fell by a third within six weeks. Picking errors rose briefly while new staff learned the layout, then returned to the old rate. The change costs more in supervision, but it removed the Friday backlog entirely.
</TONE>

<RULES>
Baseline: Text changes come only from chat history draft. Read source corpus only to flag unverified claims and check [secondary only] tags — never to add content.
Priority: Retain all source-grounded findings; remove padding and restatements only. Vendor-only claims: keep, append "[re-source: interested-party only]". Claims resting only on a third-party summary: keep, append "[secondary only]".
Hedging: Prepend epistemic qualifiers strictly to forward-looking projections and future-state claims. State historical facts, raw metrics, and current-state assessments directly. Exception: sparse-corpus caveat (Sparse corpus parameter).
Sources: Banned sources (exact matches only): none. Valid sources including all others are fully permitted — never flag or downgrade them. Vendor claims appear only as attributed claims contrasted with independent evidence, never as proof. Ethics requirements cite the issuing bar's own opinion; survey figures cite the survey's publisher; when the only source is a third-party summary, keep the claim and its hook and append [secondary only] after the hook.
Terms: Define any technical term, acronym, or domain-specific phrase unrecognizable to a managing partner with no AI background inline in parentheses on first use. Shorthand permitted after definition.
</RULES>

<PARAMETERS> Apply in this order.
1. Replacements (in listed order): leverage → use; utilize → use; robust → reliable.
2. Citations: Keep every hook in the form [Thomson Reuters/Jane Doe (2025-10)] or [Clio (2025-10)]; one source per hook. Sources section = each unique hook once, no URLs. Check [secondary only] tags against the Sources rule; add missing ones. Cross-check quantitative claims and named sources; mark unverifiable ones [unverified]. Each exception clause references a specific source-documented finding; mark any that don't [ungrounded exception].
3. Structure: Title line kept. Sections present, in order: Summary, Adoption Landscape, Benefits and Costs, Barriers and Risk, Vendor Claims vs Evidence, Assessment, Recap, Sources. Each sentence appears once. Recap paraphrases Assessment. Vendor Claims vs Evidence keeps its "undocumented by third parties" list.
4. Tone: Plain causal language per <TONE>. Assessment follows "[Firm profile] should [adopt / pilot / wait] because [specific reason from sources]."
5. Sparse corpus: Fewer than 3 distinct cited sources → append "Corpus contains [N] sources. Claims are tentative pending broader evidence." Sources predominantly vendor-only → state that limitation in Vendor Claims vs Evidence.
6. Style: Numbers as numerals; dates as Month YYYY.
</PARAMETERS>

<EXAMPLES>
Wrong: "Adoption is driven by efficiency-related value drivers across the segment."
Right: "Firms of this size piloted the tools because a single associate handles most contract intake and review backlogs delayed closings."
</EXAMPLES>
```

**Trigger 3**
````text
Audit and output the fully corrected Contract-Review Adoption Memo report from the draft generated directly above using my active custom instructions. The entire report should be plaintext markdown, beginning with ``` and ending with ```.
````

**Trigger 4 — source list** (Configure Chat cleared, chat history kept)
```text
For each citation in the Sources section of the report directly above, find the matching notebook source and give its exact URL as shown in that source. Output a table: Citation | Source title | URL. Write "not found" instead of guessing.
```

---

## Runbook (as delivered)

```
1. Sources → Deep Research (Web) → paste Prompt 1. Import cited sources + the Deep Research report, then untick the Deep Research report (S-12).
   Test run first (S-10): do steps 2–7 once, adding this line to Triggers 2 and 3: "Test run: the complete section list is Summary, Adoption Landscape and Sources." Check hooks, tags, Sources and the URL table, delete chat history, then run for real without the line.
2. Configure Chat → Custom → paste Prompt 2 (3,273 / 10,000 chars) → Save.
3. Sources panel: check only this topic's sources.
4. Chat box: Trigger 2.
5. Configure Chat → clear → paste Prompt 3 (3,614 / 10,000 chars) → Save. Keep chat history.
6. Chat box: Trigger 3. Save as "Contract-Review Adoption Memo — YYYY-MM-DD (audited)".
7. Configure Chat → clear → Save. Chat box: Trigger 4. Paste the audited report and the table into your agent for linking.
8. Reset checkboxes → delete chat history → Configure Chat → clear → next topic.
```

## Flags (as delivered)

- **Proposals:** the scope definition, the 5 dimensions, and the artifact nouns come from your agent's general knowledge. The user accepted them through `defaults`; they were never confirmed one by one.
- **Linking:** hooks stay through the audit; your agent links them from the Trigger 4 table with the script (L-1). Watch the rows the script marks for checking by hand (L-2).
- **Disputed:** D-1 (plaintext instruction): if it is unnecessary, it costs only tokens. Watch for code-fenced or escaped output that breaks the links.
- **No taxonomy:** this report has no classification labels, so the label rules (R-T, A-T, and the skeleton's Labels parameter) are omitted. Parameters are cross-referenced by name, so renumbering is safe.
- **Watch:** "Vendor Claims vs Evidence" starves if dimension 4 returns little (DR-16). Fix that by widening dimension 4, not by editing the audit (A-5).
