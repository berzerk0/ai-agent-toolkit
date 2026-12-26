# Report prompt

The report prompt goes into **Configure Chat**, and a short trigger goes into the chat box (S-1). Its job is to synthesize. Leave correcting to the audit, and use the report prompt to *prevent* structural problems: the audit fixes small things reliably and big things poorly (A-4), and it can't restore anything the report left out (A-5).

All shared rules apply in full (shared.md). This file holds only the report-specific rules.

## Contents
- Citations (R-1, R-2, R-3)
- Source counting (R-4)
- Taxonomy-driven reports (R-T1 to R-T3)
- Skeleton + trigger

---

## Citations

**R-1. Take the URL burden off the report prompt; emit hooks only.**
Making the report prompt find, format, and embed URLs while it writes analytical prose causes citations to drop out. In the report pass, output citation hooks only. The audit keeps them, and the linking step (L-1) turns them into links afterward. This is the middle link of the **citation contract**: the hook format here must match the audit's exactly, and the hook text is what the linking script matches on.
*E.g. Report outputs: `[Publisher/Author (YYYY-MM)]`. After linking: `([Publisher/Author (YYYY-MM)](URL))`.*
Hook format: put the publisher first, then the author if one is named, separated by a slash, then the publication date: year and month where known, year alone, or `n.d.` for undated sources (books, datasets, some documents). Filled examples: `[Thomson Reuters/Jane Doe (2025-10)]`, or with no named author, `[Clio (2025-10)]`. One source per hook; several sources become several hooks separated by semicolons. Include a filled example in the prompt itself, because a placeholder like "Publisher/Author" gets copied literally. Tags such as `[stale]` or `[secondary only]` go after the hook's closing bracket, separated by a space, never inside it.

**R-2. Account for collisions with the native citation system.**
Gemini Notebook's hardcoded inline citation bubbles ([1], [2]) can't be removed. Custom citation instructions can collide with them, causing duplicate references, broken markdown, or the model trying to satisfy both your format and its own retrieval citations at once.
*E.g. If a custom inline citation format produces garbled output, the native system may be overriding it. Test custom citation instructions against a simple corpus first to see how they collide, before applying them to a full pipeline.*

**R-3. Tell the model to cite primary publishers, not research-note containers.**
When research notes are uploaded as sources, the model cites the container ("Research Notes", "Markdown") instead of the original publisher named inside it. This takes an explicit instruction.
*E.g. "When extracting a finding from a research note, identify the original primary publisher embedded next to that finding and cite only the primary publisher. Never attribute data to container file names."*

---

## Source counting

**R-4. Don't rely on the model to count sources mid-generation.**
An LLM can't reliably keep a running source count while it synthesizes analytical prose, so sparse-corpus detection based on counting is inconsistent here.
*E.g. Remove source-count thresholds from the report prompt. Leave sparse-corpus evaluation to the audit (A-6), which can assess the finished report against the source list in session context.*

---

## Taxonomy-driven reports

Some reports classify each topic into a named category (risk tiers, maturity levels, status labels, displacement labels) based on the source evidence. These designs raise structural problems that open-ended reports don't.

**R-T1. Label repetition is structural, not a prompt failure.**
When a report must state a classification in the summary, the assessment, and the recap, the label appears several times by design. The fix is not to remove the label. Confine the formal label syntax to the summary and assessment fields, and have every other section express the same meaning in plain causal language (S-21). This is the **label contract**: the audit must preserve the same scope.

**R-T2. Exception syntax amplifies the repetition.**
If the classification system allows qualified labels ("Category A — except where [condition] applies"), the exception clause follows the label wherever it appears. Confine the full exception syntax to one field and have downstream sections paraphrase it. That cuts verbatim repetition without losing nuance.

**R-T3. Ground every exception clause in source evidence.** (= S-24)
Without a grounding constraint, the model writes analytical labels ("except where configuration complexity applies") instead of observable conditions. Require each exception to reference a specific documented finding or capability. The audit verifies this (A-T2).

---

## Skeleton

Adapt this skeleton rather than copying it (S-19). The bracketed parts come from the brief. Keep each rule in one place (S-14).

```text
<PERSONA>
Write as a [role] producing a [document type] for [audience]. Active voice, no first-person pronouns, prose outside structured fields.
</PERSONA>

<TONE>
Match the register of this example. Its subject matter is unrelated; copy the voice, not the content.
[4–5 sentence domain-neutral paragraph in the target register]
</TONE>

<RULES>
1. Sources: Banned sources (exact matches only): [list, or "none"]. Valid sources including [named, or "all others"] are fully permitted — never flag or downgrade them. [Interested-party] claims appear only as attributed claims contrasted with independent evidence, never as proof. [Claim-source map, e.g. "Requirements and deadlines cite the issuing body's own publication; when the only source is a third-party summary, keep the claim and its hook and append [secondary only] after the hook."]
2. Citations: After each sourced claim, write one hook per source, separated by semicolons: [Publisher/Author (YYYY-MM)], e.g. [Thomson Reuters/Jane Doe (2025-10)], or [Clio (2025-10)] when no author is named. When a finding comes from a research note, cite the original primary publisher named next to that finding; attribute nothing to container file names.
3. Hedging: Prepend epistemic qualifiers strictly to forward-looking projections and future-state claims. State historical facts, raw metrics, and current-state assessments directly.
4. Terms: Define any technical term, acronym, or domain-specific phrase unrecognizable to [reader from Purpose] inline in parentheses on first use. Shorthand permitted after definition.
5. Exceptions: Every exception or qualifier references a specific finding named in the source corpus, with technical terms defined inline.
6. [Taxonomy only] Labels: Formal label syntax appears only in [Summary] and [Assessment]. Every other section expresses the same meaning in plain causal language.
</RULES>

<OUTPUT>
Raw plaintext markdown only. All citations and links appear as plaintext markdown syntax. [If the report may contain code: Code and config blocks use ~~~ fences.]
Title line: "# [Report name]" [light setting: "# [Report name] (unaudited)"]

## [Summary — optional]
[What it states; for taxonomy reports, the formal label.]

## [Section 1]
Open with [positive direction, e.g. adoption metrics, deployment rates, historical baselines].

## [Section 2]
[What it covers; what it opens with.]

## [Gap section, or an existing section named in the brief]
Report what the sources leave undocumented, as "undocumented by third parties".

## [Assessment]
State the classification as: "[Subject] [outcome] because [specific reason from sources]."

## [Recap]
Paraphrase the assessment in plain causal language.

## [Sources]
List each cited source once, by its hook. Links are added after the audit.
</OUTPUT>

<EXAMPLES>
Wrong: "[formulaic / label-driven phrasing typical of this domain]"
Right: "[Subject] requires [outcome] because [specific reason from sources]."
</EXAMPLES>
```

**Trigger** (chat box):
```text
Generate the report using my active custom instructions for TARGET TOPIC: [Name]
```

## Before delivering

- every rule appears exactly once (S-14);
- no instruction is phrased as a prohibition when it could be positive (S-13);
- the report contains no sentence-count targets (W-4) and no source-count thresholds (R-4);
- the prompt has a filled hook example with one source per hook, and its hook format matches the audit's character for character;
- the claim-source map from the brief is in the Sources line, with the `[secondary only]` tag (S-26);
- the section names, including [Sources] and the gap section, are exactly the ones the audit lists;
- the Sources line, the Terms line, and the hedging sentence are this run's final wording, and the audit will copy them verbatim.
- the <EXAMPLES> Wrong line is a plausible failure written in the topic's own register (on a first run there's no live output, so write the generic, label-driven sentence this topic's sources would tempt the model into), and the Right line uses the causal template;
- the title line is present, and in the light setting it ends with "(unaudited)";
- if the report may contain code, the `~~~` fence rule is in the output rules (audit.md § Skeleton);
- the prompt is no more than 10,000 characters (`wc -c`; shared.md § Surfaces).
