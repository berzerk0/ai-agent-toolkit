# Audit prompt

The audit runs after the first-pass report. Clear Configure Chat and load the audit prompt; **keep** the chat history, because the audit reads the draft from it (S-4). The audit outputs a fully corrected report in a single pass, as raw plaintext markdown. That makes it a regeneration task rather than a review checklist, and that changes which instructions the model can follow.

These shared rules apply in full: S-1, S-4, S-5, S-13, S-14, S-15 (same list as the report), S-17, S-18, S-19, S-20 (own copy of the tone example), S-22, S-23 (same block as the report, including the sparse-corpus exception), S-25 (same reader). This file holds only the audit-specific rules.

## Contents
- Inputs and load (A-1, A-2)
- Competing mandates (A-3, A-4, A-5)
- Correction rules (A-6, A-7, A-8, A-9, A-10)
- Ordering and trigger (A-11, A-12)
- Taxonomy-driven reports (A-T1, A-T2)
- Skeleton + trigger

---

## Inputs and load

**A-1. Use the draft as the only text baseline, and read the corpus only for verification.**
The chat history and the source corpus do different jobs:
- **Chat history draft**: the only source of report text. Every sentence in the output comes from the draft, possibly corrected.
- **Source corpus**: read-only. Read it for exactly two things: to flag unverified claims (A-10) and to check which claims rest only on a secondary summary (S-26). New content never comes from the corpus, and neither do URLs (W-6).
- **Bibliography**: unique hooks taken from the finalized inline citations, without URLs. The linking step adds them (L-1).

Write this as one rule in the prompt and reference it downstream. Don't restate it in the parameters (S-14).
*E.g. "Text changes come only from the chat history draft. Read the source corpus only to flag unverified claims and check [secondary only] tags — never to add content."*

**A-2. Account for context saturation.**
Three things load at once: the first-pass report in chat history, the full corpus, and the audit instructions. That risks instruction dropout, or structural anchoring, where the model repeats the draft instead of correcting it. The two-pass design reduces this risk but doesn't remove it.
*E.g. Keep the audit prompt as short as you can without losing coverage. Densify it: drop articles, collapse verbose phrases, use short synonyms.*

---

## Competing mandates

**A-3. Single-pass regeneration changes how instructions fail.**
In one pass, the audit has to evaluate the draft, identify failures, and regenerate prose. Rules that hold up in a review-only context can fail here, so resolve competing mandates with an explicit priority rule.
*E.g. "Retain 100% of original data" vs "remove redundant sentences" → "Retain all source-grounded findings; remove padding and restatements only."* With a vendor-claim policy in place, say whether a claim resting on a banned source counts as "source-grounded", following the run's answer: flag and request a new source, or delete.

**A-4. Correction confidence falls the further the output departs from the draft.**
Small corrections, such as word substitutions and citation fixes, are reliable. Paragraph rewrites and reorganization are not. Under heavy load the model also anchors to the draft's structure, so if structural correction is critical, put it first (A-11). Prevent structural problems in the report prompt rather than relying on the audit to fix them, and accept that minor stylistic failures may persist.

**A-5. The audit can't correct what the first-pass report omitted.**
The audit has no view of what the report silently dropped, so it can't insert missing sections or findings.
*E.g. If a required section is consistently missing, fix the report prompt, not the audit.*

---

## Correction rules

**A-6. Sparse-corpus evaluation belongs in the audit.**
The audit judges a finished report rather than one mid-synthesis, so it is better placed than the report prompt to notice a sparse corpus. It holds no master source index, though, so treat the threshold as a signal, not a hard count. Qualitative judgments (speculative, vendor-only, or evidentiary sources) need the report in context, so they belong here too.
*E.g. "Fewer than 3 distinct cited sources → append: 'Corpus contains [N] sources. Claims are tentative pending broader evidence.'"* Place the caveat at the top of the affected section or at the end of the report; the linking script keeps text in either place. This is the exception recorded in the S-23 hedging block: append the caveat line, and leave sentence-level hedging alone.

**A-7. Add explicit anti-redundancy instructions.**
The audit can reintroduce repetition while it corrects. Tell it to preserve the scope boundaries the report prompt set, and phrase that positively (S-13).
*E.g. "Classification label appears only in [Summary] and [Assessment]. Each sentence appears once. [Recap] paraphrases [Assessment]."*

**A-8. Use a hard replacement list for jargon that must never appear.**
Under correction load, a general plain-language instruction misses specific terms the draft inherited. Explicit replacements are more reliable.
*E.g. "Term A → plain equivalent." Apply the list as a mechanical pre-pass (see A-11).*

**A-9. Give the replacement list an explicit application order.**
If one replacement produces a term that another replacement targets, an unordered list gives inconsistent results. Either order the list so these collisions resolve correctly, or make each replacement atomic.

**A-10. The audit tends to accept first-pass hallucinations.**
Attention favors text already in the chat history, so a convincing hallucination tends to survive. Expect partial compliance.
*E.g. "Cross-check quantitative claims and named sources against the corpus; mark any claim that cannot be verified as [unverified]."*

---

## Ordering and trigger

**A-11. Order the audit parameters by correction priority.**
The model applies early parameters more reliably than later ones.
*E.g. Order: (1) output format, (2) citation repair and tag checks (no URLs; L-1), (3) classification label scope, (4) structural completeness, (5) tone and plain language, (6) stylistic details.* Sparse-corpus handling (A-6) goes after tone: it only appends a caveat. Refer to parameters by name, not number, so renumbering can't break cross-references. Run the A-8 replacement list as a mechanical pre-pass right after output format. It is cheap substitution and doesn't compete with judgment-heavy corrections.

**A-12. The audit trigger message is part of the instruction set.**
A vague trigger and a specific trigger that reinforces the key constraints produce different output.
*E.g. "Audit this" → unreliable. "Audit and output the fully corrected report from the draft generated directly above using my active custom instructions. The entire report should be plaintext markdown, beginning with ``` and ending with ```." → consistent.*

---

## Taxonomy-driven reports

**A-T1. Preserve the label scope exactly.** If the report prompt confined classification labels to certain fields, the audit keeps exactly that scope. It neither reintroduces labels elsewhere nor strips them from the fields that own them.

**A-T2. Verify exception clauses against the sources.** The audit can check that each exception clause cites a capability documented in the sources, something the report prompt can't reliably check while generating (S-24). Add an explicit verification step.

---

## Skeleton

Adapt this skeleton rather than copying it (S-19). Densify it (A-2), except for the contract blocks marked ⟦verbatim⟧, which are copied from the report prompt character for character. Run the parameters in priority order (A-11). The output line comes before the role statement here, deliberately: in the audit, the S-18 format line opens the prompt (an exception to S-16) and isn't repeated anywhere below.

```text
Output ONLY the fully corrected report as raw plaintext markdown. No commentary, logs, or pre-report blocks.

<PERSONA>
Write as a [role] correcting a [document type] for [audience]. Active voice, no first-person pronouns.
</PERSONA>

<TONE> ⟦verbatim from report⟧
Match the register of this example. Its subject matter is unrelated; copy the voice, not the content.
[same 4–5 sentence domain-neutral paragraph as report prompt]
</TONE>

<RULES>
Baseline: Text changes come only from chat history draft. Read source corpus only to flag unverified claims and check [secondary only] tags — never to add content.
Priority: Retain all source-grounded findings; remove padding and restatements only. Banned-source claims: [keep, append "[re-source: banned source]" | delete]. [Interested-party]-only claims: [keep, append "[re-source: interested-party only]" | delete]. Claims resting only on a third-party summary: keep, append "[secondary only]".
Hedging ⟦verbatim⟧: Prepend epistemic qualifiers strictly to forward-looking projections and future-state claims. State historical facts, raw metrics, and current-state assessments directly. Exception: sparse-corpus caveat (Sparse corpus parameter).
Sources ⟦verbatim⟧: Banned sources (exact matches only): [list, or "none"]. Valid sources including [named, or "all others"] are fully permitted — never flag or downgrade them. [Interested-party] claims appear only as attributed claims contrasted with independent evidence, never as proof. [Claim-source map, as in the report.]
Terms ⟦verbatim⟧: Define any technical term, acronym, or domain-specific phrase unrecognizable to [reader] inline in parentheses on first use. Shorthand permitted after definition.
</RULES>

<PARAMETERS> Apply in this order.
1. Replacements (in listed order): [Term A → plain A]; [Term B → plain B].
2. Citations: Keep every hook in the form [Publisher/Author (YYYY-MM)], e.g. [Thomson Reuters/Jane Doe (2025-10)] or [Clio (2025-10)]; one source per hook. Hooks naming research notes, the Deep Research report, or file names → replace with the primary publisher named beside the finding. [Sources] = each unique hook once, no URLs. Check [secondary only] tags against the Sources rule; add missing ones. Cross-check quantitative claims and named sources; mark unverifiable ones [unverified]. Each exception clause references a specific source-documented finding; mark any that don't [ungrounded exception].
3. Labels [taxonomy only]: Classification label appears only in [Summary] and [Assessment].
4. Structure: Title line kept. [If the report may contain code: Code and config blocks keep ~~~ fences.] Sections present, in order: [exact list from report, including gap section and Sources]. Each sentence appears once. [Recap] paraphrases [Assessment].
5. Tone: Plain causal language per <TONE>. Key fields follow "[Subject] [outcome] because [specific reason from sources]."
6. Sparse corpus: Fewer than [3] distinct cited sources → append "Corpus contains [N] sources. Claims are tentative pending broader evidence." Sources predominantly vendor-only or speculative → state that limitation in [field].
7. Style: [minor stylistic details].
</PARAMETERS>

<EXAMPLES>
Wrong: "The primary categorical driver is Factor Y."
Right: "[Subject] requires [outcome] because [specific reason from sources]."
</EXAMPLES>
```

**Trigger** (chat box). It contains triple backticks, so deliver it inside a four-backtick fence. Name the report, so a leftover draft in the chat can't be picked up instead (S-9):
````text
Audit and output the fully corrected [Report name] report from the draft generated directly above using my active custom instructions. The entire report should be plaintext markdown, beginning with ``` and ending with ```.
````
Deliver it directly under the audit prompt, and the source-list trigger (L-1) directly under it. For a draft saved as a note, use the recovery trigger (shared.md § Recovery).

**Code in the report.** The trigger wraps the whole report in triple backticks, so any code or config blocks inside the report must use `~~~` fences. Put that in the report prompt's output rules and keep it in the audit.

## Before delivering

Confirm each of these against the report prompt:
- Every ⟦verbatim⟧ block matches the report character for character (diff them).
- The hook format and the filled hook example match the report's exactly, and the audit keeps hooks rather than resolving them. Tags go after the hook, outside its brackets.
- Exception verification sits outside the taxonomy-only parameter.
- The section list in parameter 4 matches the report's section names exactly.
- The baseline rule appears once, in <RULES>, and parameters don't restate it.
- The format line appears once, at the top.
- The trigger names the report and sits directly under the prompt, followed by the source-list trigger.
- The replacement list is ordered (A-9).
- There are no sentence-count targets (W-4).
- The audit prompt is densified (A-2): no article-heavy prose or restated rules. It is no more than 10,000 characters (`wc -c`).
