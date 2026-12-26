#!/usr/bin/env python3
"""Replace citation hooks in an audited report with markdown links (shared.md L-1).

Usage:
    python3 -I resolve_hooks.py REPORT.md TABLE.md OUT.md
    python3 -I resolve_hooks.py --selftest

REPORT.md  audited report containing hooks like [Publisher/Author (YYYY-MM)].
           Paste it as Gemini output it, including any ``` wrapper; the wrapper
           and any text after the Sources section are kept.
TABLE.md   the source-list table Gemini returned for the URL lookup trigger:
           | Citation | Source title | URL |   (extra columns ignored)
OUT.md     linked report. Only the Sources section is rebuilt.

A hook is matched by exact text. Groups like [A (2026-01); B (2026-02)] are
split on "; " and each part is linked on its own; parts with no URL stay as
plain hooks. Tags (any bracketed lowercase label such as [stale],
[secondary only], [re-source: banned source]) may sit after the hook, which is
the standard position, or inside its brackets; either way they stay after the
link. Prints: hooks linked, hooks with no URL, table rows never cited, and rows
whose title or URL doesn't mention the cited publisher (check those by hand).
"""
import re
import sys

TAG = re.compile(r"(\s\[[a-z][^\[\]]*\])+$")
DATED = re.compile(r"\((?:\d{4}(?:-\d{2})?|n\.d\.)[^)]*\)\s*$")


def clean_url(u):
    u = u.split("](")[0].rstrip(".,;:*")  # drop markdown link or bold markup
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1]
    # Drop only the utm_ parts; leave the rest of the URL exactly as written.
    u, hash_, fragment = u.partition("#")
    u, _, query = u.partition("?")
    kept = "&".join(p for p in query.split("&") if not p.lower().startswith("utm_"))
    u += ("?" + kept if kept else "") + hash_ + fragment
    return u.replace("(", "%28").replace(")", "%29")


def parse_table(text):
    urls, titles = {}, {}
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or set(cells[0]) <= set(":- ") or cells[0].lower() == "citation":
            continue
        hook = cells[0].strip("`* ")
        if hook.startswith("[") and hook.endswith("]"):
            hook = hook[1:-1]
        found = re.findall(r"https?://[^\s`<>\"|]+", " ".join(cells[2:]))
        if found:
            urls[hook] = clean_url(found[0])
        titles[hook] = cells[1]
    return urls, titles


def split_sources(text):
    """Return (before, sources_block, after). The block is the '## Sources'
    heading plus the list lines under it; anything else after it is kept."""
    m = re.search(r"(?m)^## Sources[^\n]*\n", text)
    if not m:
        return text, "", ""
    lines = text[m.end():].split("\n")
    k = 0
    while k < len(lines) and (not lines[k].strip() or re.match(r"\s*([-*]|\d+\.)\s|\s*\[", lines[k])):
        k += 1
    while k > 0 and not lines[k - 1].strip():
        k -= 1
    after = "\n".join(lines[k:])
    return text[: m.start()], text[m.start(): m.end()] + "\n".join(lines[:k]), after


def resolve(report, table_text):
    urls, titles = parse_table(table_text)
    before, _, after = split_sources(report)
    used, missing, order = set(), set(), []

    def link(part):
        p = part.strip()
        m = TAG.search(p)
        tags = m.group(0) if m else ""
        key = p[: m.start()] if m else p
        if key in urls:
            if key not in used:
                order.append(key)
            used.add(key)
            return f"[{key}]({urls[key]}){tags}", True
        if DATED.search(key):
            missing.add(key)
            if key not in order:
                order.append(key)
        return f"[{p}]", False

    out, i = [], 0
    while i < len(before):
        if before[i] == "[":
            depth, j = 0, i
            while j < len(before):
                depth += before[j] == "["
                depth -= before[j] == "]"
                if depth == 0:
                    break
                j += 1
            inner = before[i + 1 : j]
            parts = inner.split("; ")
            if j < len(before) and all(DATED.search(TAG.sub("", p.strip())) for p in parts):
                results = [link(p) for p in parts]
                if any(ok for _, ok in results):
                    out.append("(" + "; ".join(r for r, _ in results) + ")")
                else:
                    out.append(before[i : j + 1])
                i = j + 1
                continue
        out.append(before[i])
        i += 1

    lines = []
    for k in sorted(set(order), key=str.lower):
        lines.append(f"- [{k}]({urls[k]})" if k in used else f"- [{k}]")
    block = "## Sources\n\n" + "\n".join(lines) + "\n"
    body = "".join(out).rstrip() + "\n\n"
    if after.strip():
        block += "\n"
    report_out = body + block + after
    odd = sorted(k for k in used if re.split(r"[/ (]", k)[0].lower() not in (titles.get(k, "") + urls[k]).lower())
    return report_out, sorted(used), sorted(missing), sorted(set(urls) - used), odd


def selftest():
    table = """| Citation | Source title | URL |
| :--- | :--- | :--- |
| [Clio (2025-10)] | Clio report | `https://clio.com/r?utm_source=x&a=1` |
| [Wiki (2024-01)] | Wiki page | https://en.wikipedia.org/wiki/Foo_(bar), see also |
| **[Acme (2025-11)]** | Acme docs | https://acme.test/d?page&q=a%20b/c&utm_medium=y#s2 |
| [Md (2025-03)] | Md page | [https://md.test/x](https://md.test/x) |
| [Star (2025-04)] | Star page | **https://star.test/x** |
| [Nope (2025-01)] | Nope | not found |
"""
    report = """```
# Title
Claim one [Clio (2025-10)] [secondary only]. Mixed [Clio (2025-10) [stale]; Nope (2025-01)]. Wiki [Wiki (2024-01)].
Not a hook [Some Other Thing]. Bold [Acme (2025-11)]. Touching [Clio (2025-10)][Acme (2025-11)]. Marked up [Md (2025-03)], [Star (2025-04)].

## Sources
- [Clio (2025-10)]

Corpus contains 2 sources. Claims are tentative pending broader evidence.
```"""
    out, used, missing, unused, odd = resolve(report, table)
    assert "([Clio (2025-10)](https://clio.com/r?a=1)) [secondary only]" in out, out
    assert "([Clio (2025-10)](https://clio.com/r?a=1) [stale]; [Nope (2025-01)])" in out, out
    assert "https://en.wikipedia.org/wiki/Foo_%28bar%29" in out, out
    assert "[Some Other Thing]" in out and "Corpus contains 2 sources" in out, out
    assert out.rstrip().endswith("```") and out.count("```") == 2, out
    assert missing == ["Nope (2025-01)"] and "- [Nope (2025-01)]" in out, out
    acme = "[Acme (2025-11)](https://acme.test/d?page&q=a%20b/c#s2)"
    assert f"Bold ({acme})" in out, out  # bold citation in the table; URL kept as written
    assert f"Touching ([Clio (2025-10)](https://clio.com/r?a=1))({acme})" in out, out
    assert "([Md (2025-03)](https://md.test/x)), ([Star (2025-04)](https://star.test/x))" in out, out  # URL cell is a link or bold
    print("selftest passed")


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) != 3:
        sys.exit(__doc__)
    report, table, out_path = argv
    out, used, missing, unused, odd = resolve(open(report, encoding="utf-8").read(), open(table, encoding="utf-8").read())
    open(out_path, "w", encoding="utf-8").write(out)
    print(f"linked: {len(used)} hooks")
    print("no URL in table (left as plain hooks):", missing or "none")
    print("table rows never cited:", unused or "none")
    print("check by hand (publisher not in title or URL):", odd or "none")


if __name__ == "__main__":
    main(sys.argv[1:])
