# Deep Research prompt

The Deep Research prompt is a **search plan**, not a writing task. Deep Research breaks each dimension into sub-queries, so the prompt's job is to define the search angles, how deep to search them, and the evidence metadata the downstream prompts depend on. Leave writing instructions to the report prompt.

Paste into Sources → Deep Research, which is web only (see shared.md § Surfaces, including what "corpus mode" means here). Write one prompt per topic, and for mode *both*, one prompt per mode. Shared rules that also apply: S-3, S-5, S-13 (positive assertions), S-14, S-19.

## Contents
- Structural / environmental (DR-1 to DR-9)
- Dimension / search-angle design (DR-10 to DR-23)
- Length and framing (DR-24, DR-25)
- Skeleton (web)
- Corpus mode (skeleton + trigger)

---

## Structural / environmental

**DR-1. Match the language to the agent type.**
Corpus mode works with "documents"; web agent mode works with "URLs". The wrong vocabulary breaks how the instruction is translated.
*E.g. "list all notebook documents used" → "list URLs already imported"*

**DR-2. Convert negative constraints into positive assertions.** (= S-13)
Gemini processes what to do more reliably than what not to do.
*E.g. "Reject all data predating 2024" → "Extract data exclusively from January 1, 2024 onward"*

**DR-3. Add recency bias within a hard temporal window.**
A broad date range lets old sources dominate. Explicit recency steers toward fresher results without narrowing the cutoff.
*E.g. Add "Prioritize sources from the most recent 12 months within the window"*

**DR-4. Anchor the dimension count in both the intro and the dimensions header.**
A count stated once decays over a long prompt: the model loses the constraint before it reaches the dimensions block.
*E.g. Intro: "across exactly 5 thematic areas" + Header: "Research Dimensions (5 total — do not add, combine, or omit)"*

**DR-5. State the current date explicitly in the temporal window.**
Agents don't reliably work out today's date for themselves, and without it recency weighting is undefined. Get the date with the `date-time` skill, or run `date +%F` if that skill isn't installed.
*E.g. "Extract data from January 1, 2024 onward. Current date: June 4, 2026. Prioritize sources from June 2025–June 2026."*

**DR-6. Ask explicitly for citation metadata.**
Deep Research won't keep the URL, the publication month, or a verbatim anchor unless told to, and the downstream citation formats fail without them. This is the start of the **citation contract**, which also needs the publisher and the named author, because together they make the audit's lookup key.
*E.g. "For every source, record publisher, named author (if any), full URL, publication date including month, and exact 10–15 word verbatim sentence anchor"*

**DR-7. Reframe state tracking as deduplication.**
Between sequential queries, track the sources already imported and exclude them. Identify them by URL in web mode and by document title in corpus mode.
*E.g. "Before each query, list URLs already imported and exclude them from this search"*

**DR-8. Hard-cap the sub-query branching depth.**
Complex dimensions spawn recursive sub-queries and can exhaust the execution budget on one topic before the others are covered.
*E.g. "Limit sub-query branching to max 3 layers per search angle"*

**DR-9. Enforce equity between documents (corpus mode).**
Large documents exert a kind of token gravity that crowds out shorter sources. Require at least one insight from every document.
*E.g. "Include at least one distinct insight from every uploaded document, regardless of length"*

---

## Dimension / search-angle design

**DR-10. Write dimensions as descriptive noun phrases, not commands.**
Deep Research turns each dimension into sub-queries, and noun phrases become search angles. Commands belong in the report prompt.
*E.g. "Map repair backlogs vs funding gaps" → "Bridge maintenance shortfalls: deferred repairs, inspection backlogs, funding gaps"*

**DR-11. Avoid academic phrasing; it pulls in academic sources.**
A dimension written like a research abstract attracts papers *about* the topic rather than real-world evidence *of* it. Anchor each dimension to where the evidence actually lives.
*E.g. "Soil microbial response to compost inputs" → "Soil microbial response to compost inputs: municipal pilot reports, agricultural extension trial results, farm soil-test records"*

**DR-12. Use exhaustive noun phrases that imply a collection.**
Agents stop once a dimension feels "satisfied". Phrasing that implies many instances keeps the search going.
*E.g. "Composting program failures" → "Multiple documented instances of composting program failures across cities of different sizes"*

**DR-13. Lead each dimension with its saturation count.**
A "locate at least 3" buried mid-sentence reads as a description rather than a hard floor. Put the count first.
*E.g. "Locate at least 3 independent instances of [topic] across [artifacts]", not "[topic]: locate at least 3..."*

**DR-14. Put the saturation and null-result rules in the global rules, not inside each dimension.**
Repeating them inside every dimension produces duplicate outputs, while one global rule covers all dimensions cleanly.
*E.g. Move "If zero results, state: 'No empirical data present'" into the Execution Rules and remove it from each dimension.*
With DR-13, the count itself still leads each dimension. What happens around the count is stated once in the global rules: what counts as independent, what to do when the floor isn't met, and the null-result statement.

**DR-15. Require cross-verification.**
Make the agent find a second source that confirms, refines, or challenges every primary claim.
*E.g. "For every primary claim, find a secondary unrelated source that confirms, refines, or challenges it"*

**DR-16. Check the dimensions against the downstream output requirements.**
A report section with no matching dimension will be source-starved. Aim for thematic coverage, not a 1:1 mirror of the report's structure. This is the **coverage contract**.
*E.g. Two report sections with no matching dimension → absorb them into one broader landscape dimension.*

**DR-17. Include both positive and negative evidence angles.**
Failure-only dimensions miss the positive data, and success-only dimensions miss the flaws. Balanced output needs both.
*E.g. "Contamination and sorting costs" + "Landfill diversion gains vs. pre-program baseline" in the same dimension*

**DR-18. Restore specific vocabulary after compression.**
High-level phrases won't surface granular detail, so check that the sub-terms survive compression. You may propose sub-terms from your general knowledge of the field, but the user confirms them.
*E.g. "Program limits" → add "contamination rates, collection costs, resident participation"*

**DR-19. Consolidate overlapping dimensions.**
Several dimensions aimed at the same output section over-concentrate the search effort. Merge them and use the freed slot for an underserved angle.
*E.g. Three barrier dimensions → one, freeing a slot for a contradiction dimension*

**DR-20. Anchor dimensions with artifact-specific nouns.**
Conceptual phrases return soft summaries. Append the specific containers where the raw evidence lives.
*E.g. "Implementation problems" → "Implementation problems: council minutes, audit reports, contractor filings, inspection records"*

**DR-21. Apply skepticism globally, not per dimension.**
Skepticism written into one dimension is enforced unevenly: the agent applies it most aggressively there and treats the global rule as background everywhere else.
*E.g. Remove inline skepticism from individual dimensions and add to the Execution Rules: "Treat all [operator / vendor / advocate] claims as idealized baselines across all dimensions"*

**DR-22. Add a contradiction-targeting dimension (default; drop it when the topic has no interested parties).**
Deep Research defaults toward consensus. Explicitly target independent evidence against the claims of parties with a stake.
*E.g. "Conflicting operator claims vs. independent audits: city auditor reports, academic evaluations, state inspection data"*

**DR-23. Add a negative-space (gap analysis) dimension (default; drop it when missing evidence wouldn't change the reader's decision).**
Agents won't report what's missing unless told to. Treat silence as data.
*E.g. "Program outcomes with zero independent measurement: list as 'undocumented by third parties'. Queries attempted: [list]. State: 'No empirical data present in current corpus/web window'"*

---

## Length and framing

**DR-24. Keep the research prompt short — about 3,000 characters.**
Users find long research prompts hard to review and paste, and in one run a 5,500-character prompt was cut to 3,000 without losing a rule. Cut example lists and restatement first. The cost: every artifact noun or product name removed is one fewer search angle (DR-18, DR-20), so keep the names that matter most to the reader and list the dropped ones under Flags.

**DR-25. Ask whether something happened; don't assume it did.**
A dimension that presupposes its answer ("find the upcoming changes") gets filled with whatever looks closest: forecasts, commentary, guesses. Phrase the dimension so that "none found" is a legitimate result, and give it a null statement.
*E.g. "Pending changes: draft standards, open comment periods, announced deadlines. If none exist, state 'No pending changes found' with queries attempted."*

---

## Skeleton (web)

Adapt this skeleton rather than copying it (S-19). The bracketed parts come from the brief. Use "URLs" in web mode and "documents" in corpus mode throughout (DR-1).

```text
Current date: [Month D, YYYY].
Research [topic] for [purpose / audience] across exactly [N] research dimensions.

Temporal window: Extract data exclusively from [Month D, YYYY] onward. Prioritize sources from [12 months before current date]–[current date].

Execution Rules (apply to every dimension):
- Before each query, list [URLs already imported | document titles already used] and exclude them from this search.
- Limit sub-query branching to max 3 layers per search angle.
- For every source, record publisher, named author (if any), full URL, publication date including month, and an exact 10–15 word verbatim sentence anchor.
- For every primary claim, find a secondary unrelated source that confirms, refines, or challenges it.
- When a secondary source summarizes [an official requirement | a study | another primary document], locate and record that original document itself (S-26).
- Treat all [interested-party] claims as idealized baselines across all dimensions.
- Count an instance as independent only when it comes from a separate publisher or artifact. [adjust]
- When a dimension yields fewer instances than its floor, report the instances found, list the queries attempted, and state: "No empirical data present in current [web window | corpus]".

Research Dimensions ([N] total — do not add, combine, or omit):
1. Locate at least [3] independent instances of [descriptive noun phrase, collection-implying]: [artifact nouns where the evidence lives].
2. Locate at least [3] independent instances of [negative-evidence angle] and [positive-evidence angle vs. baseline]: [artifact nouns].
...
[N-1]. (default; drop when there are no interested parties) Locate at least [3] independent instances of conflicting [interested-party] claims vs. independent [evaluations / data]: [artifact nouns, e.g. third-party evaluations, audits, stress-test failures, edge-case results].
[N]. (default) [Claims / features / capabilities] with zero independent [evidence]: list each as "undocumented by third parties", with queries attempted.
```

## Corpus mode

Use this when the evidence is documents already uploaded to the notebook. The research prompt goes into **Configure Chat**, a short trigger goes into the chat box, and the response is saved as **research notes** that the report then reads as a source.

Which rules still apply:
- **Unchanged:** DR-1 ("documents"), DR-7 (deduplicate by document title), DR-9 (equity across documents), DR-10 through DR-23, and S-1 (complex prompt in Configure Chat).
- **Mode-specific — DR-3 / DR-5:** if the user's documents predate the window, ask whether to drop them or to keep them with their dates marked.
- **Mode-specific — DR-6 adapted:** for every finding, the notes record the original publisher, the named author, the document title, the publication date, the URL if the document states one, and the verbatim anchor. The report's hooks (R-3) and the audit's lookup depend on this.
- **Mode-specific — DR-8:** doesn't apply; there's no web sub-query branching.

```text
Current date: [Month D, YYYY].
Extract findings on [topic] for [purpose / audience] from the selected documents across exactly [N] research dimensions. Output research notes only; synthesis happens later.

Execution Rules (apply to every dimension):
- Include at least one distinct insight from every selected document, regardless of length.
- Before each dimension, list document titles already used for it and draw new instances from other documents first.
- For every finding, record: original publisher, named author (if any), document title, publication date including month (or "n.d."), URL if the document states one, and an exact 10–15 word verbatim sentence anchor.
- When a finding is quoted inside a document from another publisher, record the original publisher, not the containing document.
- For every primary claim, find a second document that confirms, refines, or challenges it.
- Treat all [interested-party] claims as idealized baselines across all dimensions.
- When a dimension yields fewer instances than its floor, report what was found and state: "No empirical data present in current corpus".

Research Dimensions ([N] total — do not add, combine, or omit):
1. Locate at least [3] independent instances of [descriptive noun phrase]: [artifact nouns as they appear in these documents].
...
[N]. [Claims / capabilities] with zero independent support in the corpus: list each as "undocumented by third parties".

Output: raw plaintext markdown. One heading per dimension; one bullet per finding with its metadata line.
```

**Trigger 1** (chat box). Adjust it if the user's setup needs different wording:
```text
Run the research plan in my active custom instructions across all selected documents for TARGET TOPIC: [Name]. Output the complete research notes as raw plaintext markdown.
```

**Hooks for documents:** keep the same form, `[Publisher/Author (YYYY-MM)]`, using `n.d.` when the date is unknown. If a source has no URL, the source-list table says "not found" and the linking script leaves that hook as plain text in `[Sources]` (L-1).

---

## Before delivering

- the count matches in both places (DR-4);
- every evidence-bearing report section is fed by at least one dimension, and the gap dimension's findings have a named report section (DR-16, DR-23);
- each dimension's phrasing is noun-based, collection-implying, and artifact-anchored (DR-10, DR-12, DR-20);
- no skepticism or null-result rule sits inside a dimension (DR-14, DR-21);
- the vocabulary matches the mode; corpus mode uses the Corpus skeleton and Trigger 1, and web mode uses the web skeleton (DR-1, DR-9);
- the current date is stated, taken from the system clock (DR-5);
- every proposed artifact noun is either confirmed by the user or listed under Flags;
- the prompt is around 3,000 characters, and any names dropped to get there are listed under Flags (DR-24);
- no dimension presupposes its answer; each can legitimately come back empty (DR-25);
- the original-document rule is present when the brief has a claim-source map (S-26).
