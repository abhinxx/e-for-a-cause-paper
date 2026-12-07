"""Turn the coded interviews into the Section 4 results.

Reads (all local):
    analysis/codebook.csv        37 concepts -> 22 themes -> 5 dimensions (public)
    analysis/rules.csv           the unwritten rules members describe (public)
    private/coding/segments.csv  every turn of the five interviews (private, verbatim)
    private/coding/codes.csv     one row per code given to a member turn (private)
    private/coding/links.csv     where a member links a practice to a change in coping (private)
    private/coding/quotes.csv    representative quotes picked for the paper (private)

Writes, public (safe for GitHub: labels and counts, no quotes, no names):
    analysis/output/figure-1-data-structure.svg
    analysis/output/figure-2-model.svg
    analysis/output/README.md    (figures + tables, the page GitHub shows)

Writes, private (verbatim quotes, stays on this computer):
    private/output/quote-bank.md       every coded turn, by concept
    private/output/evidence-matrix.md  which member supports which theme
    private/output/table-2-quotes.md   the quote table for the paper

What the numbers mean: how many of the five members said something, and how
often. That is bookkeeping, not statistics. With five interviews, a count only
shows how widely something is shared.

Usage: python3 tools/analyse.py        (standard library only)
"""
import csv
import html
import sys
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIV = ROOT / "private"
OUT_PUBLIC = ROOT / "analysis" / "output"
OUT_PRIVATE = PRIV / "output"
MEMBERS = "ABCDE"


def read(path):
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for i, r in enumerate(rows, 2):  # an unquoted comma shifts columns and silently cuts text
        if None in r or None in r.values():
            sys.exit(f"{path.name} line {i}: wrong number of columns (put text with commas in double quotes)")
    return rows


# ---------------------------------------------------------------- load + check
def load():
    book = read(ROOT / "analysis" / "codebook.csv")
    concepts = {c["key"]: c for c in book}
    segs = {s["segment_id"]: s for s in read(PRIV / "coding" / "segments.csv")}
    codes = read(PRIV / "coding" / "codes.csv")
    links = read(PRIV / "coding" / "links.csv")
    rules = read(ROOT / "analysis" / "rules.csv")
    qpath = PRIV / "coding" / "quotes.csv"
    quotes = read(qpath) if qpath.exists() else []

    errors = []
    for c in codes:
        s = segs.get(c["segment_id"])
        if s is None:
            errors.append(f"code on unknown turn {c['segment_id']}")
        elif s["role"] != "member":
            errors.append(f"code on an interviewer turn {c['segment_id']}")
        if c["concept"] not in concepts:
            errors.append(f"unknown concept {c['concept']} on {c['segment_id']}")
    for k in links:
        for seg in k["evidence"].split(";"):
            if seg not in segs:
                errors.append(f"link {k['link_id']} cites unknown turn {seg}")
    for q in quotes:  # every piece between "..." must appear in the turn, in order
        s = segs.get(q["segment_id"])
        pos = 0
        for part in (p.strip() for p in q["excerpt"].split("...") if p.strip()):
            i = s["text"].find(part, pos) if s else -1
            if i < 0:
                errors.append(f"quote {q['segment_id']} is not verbatim: {part!r}")
                break
            pos = i + len(part)
    if errors:
        sys.exit("Fix these first:\n  " + "\n  ".join(errors))
    return concepts, segs, codes, links, rules, quotes


# ---------------------------------------------------------------- counting
def count(concepts, segs, codes, links, rules):
    themes = {}      # theme_id -> info
    dims = {}        # dimension_id -> name
    for c in concepts.values():
        t = themes.setdefault(c["theme_id"], {"name": c["theme"], "dim": c["dimension_id"],
                                              "concepts": [], "members": set(), "turns": set()})
        t["concepts"].append(c["key"])
        dims[c["dimension_id"]] = c["dimension"]

    cmembers = defaultdict(set)
    cturns = defaultdict(set)
    for c in codes:
        m = c["segment_id"][0]
        cmembers[c["concept"]].add(m)
        cturns[c["concept"]].add(c["segment_id"])
        t = themes[concepts[c["concept"]]["theme_id"]]
        t["members"].add(m)
        t["turns"].add(c["segment_id"])

    # where members locate the change in their coping (learning-layer codes only)
    source = defaultdict(Counter)
    for c in codes:
        if c["layer"] == "learning":
            source[c["segment_id"][0]][c["source"]] += 1

    # unwritten rules: which members describe each one
    rule_members = defaultdict(set)
    for c in codes:
        if c["rule"]:
            rule_members[c["rule"]].add(c["segment_id"][0])

    # member-reported links from a community practice to a change in coping
    learn_links = [k for k in links if k["kind"] == "learning"]
    cost_links = [k for k in links if k["kind"] == "cost"]

    def theme_of(key):
        return concepts[key]["theme_id"] if key in concepts else None

    linked_members = defaultdict(set)   # learning theme -> members who link it to the community
    for k in learn_links:
        linked_members[theme_of(k["to_key"])].add(k["member"])

    # result level, rules from analysis/results-map.md
    for tid, t in themes.items():
        n = len(t["members"])
        is_rule = any(r["concept_key"] in t["concepts"] and len(rule_members[r["rule_id"]]) >= 2
                      for r in rules)
        if n >= 4:
            t["level"] = "primary"
        elif is_rule or n >= 2:
            t["level"] = "secondary"
        else:
            t["level"] = "tertiary"
    return dict(codes=codes, themes=themes, dims=dims, cmembers=cmembers, cturns=cturns, source=source,
                rule_members=rule_members, learn_links=learn_links, cost_links=cost_links,
                linked_members=linked_members, theme_of=theme_of)


# ---------------------------------------------------------------- SVG helpers
FONT = "Helvetica, Arial, sans-serif"


def esc(s):
    return html.escape(s, quote=True)


def text_block(x, y, lines, size=12, weight="normal", anchor="start", fill="#1a1a1a", lh=None):
    lh = lh or round(size * 1.3)
    out = [f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
           f'fill="{fill}" text-anchor="{anchor}">']
    for i, line in enumerate(lines):
        out.append(f'<tspan x="{x}" dy="{0 if i == 0 else lh}">{esc(line)}</tspan>')
    out.append("</text>")
    return "".join(out)


def wrap(s, width):
    return textwrap.wrap(s, width) or [""]


# ---------------------------------------------------------------- Figure 1
def figure_1(concepts, c):
    themes, dims = c["themes"], c["dims"]
    W = 1100
    X1, W1 = 20, 430      # concepts
    X2, W2 = 500, 300     # themes
    X3, W3 = 850, 230     # dimensions
    y = 70
    parts = []
    for did in sorted(dims):
        dim_top = y
        tids = sorted(t for t in themes if themes[t]["dim"] == did)
        for tid in tids:
            t = themes[tid]
            th_top = y
            for key in t["concepts"]:
                lines = wrap(concepts[key]["concept"].replace('"', "\u201c", 1).replace('"', "\u201d", 1), 62)
                h = 14 * len(lines) + 12
                n = len(c["cmembers"][key])
                parts.append(f'<rect x="{X1}" y="{y}" width="{W1}" height="{h}" rx="4" fill="#ffffff" stroke="#b9b9b9"/>')
                parts.append(text_block(X1 + 10, y + 17, lines, 12))
                parts.append(text_block(X1 + W1 - 8, y + 17, [f"{n}/5"], 10, anchor="end", fill="#8a8a8a"))
                parts.append(f'<line x1="{X1 + W1}" y1="{y + h / 2}" x2="{X2 - 4}" y2="{y + h / 2}" stroke="#9a9a9a" stroke-width="1"/>')
                y += h + 6
            th_h = y - 6 - th_top
            tl = wrap(t["name"], 30)
            need = 15 * len(tl) + 30          # name lines + member count line + padding
            if th_h < need:                   # short block: stretch the theme box, leave a gap under the concept
                y += need - th_h
                th_h = need
            ty = th_top + th_h / 2 - (15 * len(tl) + 14) / 2 + 11
            parts.append(f'<rect x="{X2}" y="{th_top}" width="{W2}" height="{th_h}" rx="5" fill="#f4f4f4" stroke="#333" stroke-width="1.4"/>')
            parts.append(text_block(X2 + 12, ty, tl, 13, "bold", lh=15))
            parts.append(text_block(X2 + 12, ty + 15 * len(tl) + 1, [f"{len(t['members'])} of 5 members"], 10.5, fill="#6b6b6b"))
            parts.append(f'<line x1="{X2 + W2}" y1="{th_top + th_h / 2}" x2="{X3 - 4}" y2="{th_top + th_h / 2}" stroke="#555" stroke-width="1.2"/>')
            y += 6
        dim_h = y - 12 - dim_top
        dl = wrap(dims[did], 20)
        dy = dim_top + dim_h / 2 - (len(dl) * 18) / 2 + 14
        parts.append(f'<rect x="{X3}" y="{dim_top}" width="{W3}" height="{dim_h}" rx="6" fill="#e6eefc" stroke="#2f5fbf" stroke-width="1.8"/>')
        parts.append(text_block(X3 + W3 / 2, dy, dl, 15, "bold", "middle", "#173a80", 18))
        y += 22
    H = y + 10
    head = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        text_block(X1, 30, ["First-order concepts (members' words)"], 14, "bold"),
        text_block(X2, 30, ["Second-order themes"], 14, "bold"),
        text_block(X3, 30, ["Aggregate dimensions"], 14, "bold"),
        text_block(X1, 50, ["n/5 = members who said it"], 11, fill="#6b6b6b"),
    ]
    return "\n".join(head + parts + ["</svg>"])


# ---------------------------------------------------------------- Figure 2
def figure_2(concepts, c):
    themes = c["themes"]
    W, H = 1100, 640

    def tlist(did, min_members=2):
        rows = []
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            t = themes[tid]
            if len(t["members"]) >= min_members:
                rows.append(f"{t['name']} ({len(t['members'])}/5)")
        return rows

    def box(x, y, w, title, items, fill, stroke, dash="", title_fill="#1a1a1a"):
        lines = []
        for it in items:
            for i, l in enumerate(wrap(it, int(w / 6.6) - 3)):
                lines.append(("\u2022 " if i == 0 else "   ") + l)
        h = 40 + 15 * len(lines) + 10
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{d}/>',
             text_block(x + 14, y + 25, [title], 15, "bold", fill=title_fill),
             text_block(x + 14, y + 47, lines, 12, lh=15)]
        return "\n".join(s), h

    n_link = len({k["member"] for k in c["learn_links"]})
    n_cost = len({k["member"] for k in c["cost_links"]})
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
             '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
             '<path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>'
             '<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
             '<path d="M0,0 L10,5 L0,10 z" fill="#8a8a8a"/></marker></defs>']

    b1, h1 = box(20, 150, 230, "Facing uncertainty", tlist("D1"), "#ffffff", "#333")
    b2, h2 = box(320, 120, 330, "Learning from the community", tlist("D2"), "#e6eefc", "#2f5fbf", title_fill="#173a80")
    b4, h4 = box(740, 150, 340, "Changed ways of coping", tlist("D4"), "#ffffff", "#333")
    b5, h5 = box(740, 10, 340, "Foundations from outside the community", ["Coping learned earlier in life (5/5)", "University taught little about founding (5/5)"], "#fafafa", "#8a8a8a", "6 4")
    def cm(key):
        return f"{concepts[key]['concept'].strip(chr(34))} ({len(c['cmembers'][key])}/5)"

    rules = [themes[t]["name"] + f" ({len(themes[t]['members'])}/5)" for t in ("T10", "T11", "T12", "T13")]
    rules.append(f"One member: {themes['T14']['name'].lower()} (1/5)")
    b3, h3 = box(320, 120 + h2 + 70, 330, "Unwritten rules carry the practices", rules, "#fff6e5", "#b7791f", title_fill="#7a4d06")
    costs = [cm("C_no_break"), cm("C_fall_behind"), cm("C_disillusion")]
    b6, h6 = box(740, 120 + h2 + 70, 340, f"Costs ({len(themes['T15']['members'])}/5)", costs, "#fdecec", "#b03a3a", title_fill="#7a1f1f")
    parts += [b1, b2, b4, b5, b3, b6]

    y_mid1 = 150 + h1 / 2
    parts.append(f'<line x1="250" y1="{y_mid1}" x2="316" y2="{y_mid1}" stroke="#333" stroke-width="2" marker-end="url(#a)"/>')
    y_mid2 = 150 + h4 / 2
    parts.append(f'<line x1="650" y1="{y_mid2}" x2="736" y2="{y_mid2}" stroke="#333" stroke-width="2.4" marker-end="url(#a)"/>')
    parts.append(text_block(693, y_mid2 - 26, [f"{n_link} of 5 members", "link the two"], 11, "bold", "middle", "#173a80"))
    # foundations -> coping (complement)
    parts.append(f'<line x1="910" y1="{10 + h5}" x2="910" y2="146" stroke="#8a8a8a" stroke-width="1.6" stroke-dasharray="5 4" marker-end="url(#g)"/>')
    parts.append(text_block(918, 10 + h5 + (146 - 10 - h5) / 2 + 4, ["adds to"], 11, fill="#6b6b6b"))
    # rules <-> community practices
    y_r = 120 + h2 + 70
    parts.append(f'<line x1="485" y1="{y_r - 2}" x2="485" y2="{120 + h2 + 4}" stroke="#b7791f" stroke-width="1.8" marker-end="url(#a)"/>')
    parts.append(text_block(492, y_r - 30, ["shape"], 11, fill="#7a4d06"))
    # rules -> costs
    y_c = y_r + min(h3, h6) / 2
    parts.append(f'<line x1="650" y1="{y_c}" x2="736" y2="{y_c}" stroke="#b03a3a" stroke-width="1.8" marker-end="url(#a)"/>')
    parts.append(text_block(693, y_c - 22, [f"{n_cost} of 5 members", "report a cost"], 11, "bold", "middle", "#7a1f1f"))
    bottom = max(y_r + h3, y_r + h6) + 40
    parts.append(text_block(20, bottom - 12, ["(n/5) = members who raised the theme. Linked = the member says the practice changed how they cope. Tentative model, built from five retrospective interviews."], 11, fill="#6b6b6b"))
    parts[0] = parts[0].replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{bottom}" viewBox="0 0 {W} {bottom}"')
    parts[1] = f'<rect width="{W}" height="{bottom}" fill="#ffffff"/>'
    parts.append("</svg>")
    return "\n".join(parts)


# ---------------------------------------------------------------- tables (public)
def tables_md(concepts, c, rules):
    themes, dims = c["themes"], c["dims"]
    out = ["# Section 4 results: figures and tables", "",
           "Generated by `tools/analyse.py` from the coded interviews. Do not edit by hand; rerun the script instead. "
           "What the results mean in words is in [`../findings.md`](../findings.md).", "",
           "**This page shows labels and counts only.** Quotes and who-said-what stay off GitHub (participants were promised confidentiality). "
           "\"4/5\" always means: four of the five members said it.", "",
           "## How to read this", "",
           "1. **Figure 1** is the standard way to show qualitative results (the Gioia method). Read it from left to right: "
           "what members said in their own words (left) is grouped into themes (middle), and themes into five big dimensions (right).",
           "2. **Figure 2** puts the dimensions in order: members face uncertainty, learn from the community, and change how they cope. "
           "Unwritten rules shape the community and bring costs. Earlier life adds to all of it.",
           "3. **Tables A to D** give the counts behind the figures. With five interviews these are not statistics; "
           "they only show whether something is one person's view or shared.", "",
           "## Figure 1. Data structure", "", "![Figure 1. Data structure](figure-1-data-structure.svg)", "",
           "## Figure 2. Tentative model", "", "![Figure 2. Tentative model](figure-2-model.svg)", ""]

    out += ["## Table A. Themes and how widely they are shared", "",
            "| Dimension | Theme | Members | Turns | Level |", "|---|---|:-:|:-:|---|"]
    for did in sorted(dims):
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            t = themes[tid]
            out.append(f"| {dims[did]} | {t['name']} | {len(t['members'])}/5 | {len(t['turns'])} | {t['level']} |")
    out += ["", "*Turns* = member answers coded with this theme. *Level* follows `analysis/results-map.md`: "
            "primary = at least 4 of 5 members; secondary = 2 or 3 members, or an unwritten rule at least 2 members describe; "
            "tertiary = one member (reported as a contrast, not a finding).", ""]

    out += ["## Table B. Where members' coping comes from", "",
            "Left column: answers about coping the member already had before the programme. "
            "Other columns: answers describing a change in how they cope, sorted by what the member says caused it.", "",
            "| Member | Coping from before | Change credited to the community | Community plus something else | Change with no cause named | Change credited to earlier life |",
            "|:-:|:-:|:-:|:-:|:-:|:-:|"]
    tot = Counter()
    before = Counter(r["segment_id"][0] for r in c["codes"] if concepts[r["concept"]]["theme_id"] == "T20")
    for m in MEMBERS:
        s = c["source"][m]
        tot.update(s)
        out.append(f"| {m} | {before[m]} | {s['community']} | {s['mixed']} | {s['own']} | {s['earlier']} |")
    out.append(f"| **All** | **{sum(before.values())}** | **{tot['community']}** | **{tot['mixed']}** | **{tot['own']}** | **{tot['earlier']}** |")
    n_credit = sum(1 for m in MEMBERS if c["source"][m]["community"] + c["source"][m]["mixed"])
    out += ["", f"Every member brings coping from before (5 of 5). {n_credit} of 5 members also credit the community with a change. "
            "Read across a row: the community adds to what the member already had; it does not replace it.", ""]

    out += ["## Table C. Links members draw between a practice and a change in coping", "",
            "| Community practice | Change in coping | Members |", "|---|---|:-:|"]
    pairs = defaultdict(set)
    for k in c["learn_links"]:
        f = themes[c["theme_of"](k["from_key"])]["name"] if c["theme_of"](k["from_key"]) else "The programme overall"
        t = themes[c["theme_of"](k["to_key"])]["name"]
        pairs[(f, t)].add(k["member"])
    for (f, t), ms in sorted(pairs.items(), key=lambda x: (-len(x[1]), x[0])):
        out.append(f"| {f} | {t} | {len(ms)} |")
    out += ["", f"Members with at least one such link: **{len({k['member'] for k in c['learn_links']})} of 5**.", ""]

    out += ["## Table D. Unwritten rules", "",
            "| Rule as members describe it | Members | Stated in official material? |", "|---|:-:|---|"]
    for r in sorted(rules, key=lambda r: -len(c["rule_members"][r["rule_id"]])):
        n = len(c["rule_members"][r["rule_id"]])
        if n:
            out.append(f"| {r['rule']} | {n}/5 | to check (Discussion) |")
    out += ["", "A rule counts as part of the hidden curriculum if at least 2 members describe it and the programme's own material does not state it. "
            "The comparison with the official E-Lab material belongs to the Discussion section.", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- private outputs
def private_outputs(concepts, segs, codes, links, quotes, c):
    themes = c["themes"]
    OUT_PRIVATE.mkdir(parents=True, exist_ok=True)

    # quote bank
    by_concept = defaultdict(list)
    for r in codes:
        by_concept[r["concept"]].append(r)
    qb = ["# Quote bank (PRIVATE: verbatim, never commit)", ""]
    for tid in sorted(themes):
        t = themes[tid]
        qb += [f"## {tid} {t['name']} ({len(t['members'])}/5)", ""]
        for key in t["concepts"]:
            qb += [f"### {concepts[key]['concept']}", ""]
            for r in by_concept[key]:
                src = f", {r['source']}" if r["source"] else ""
                qb.append(f"- **{r['segment_id']}** ({r['layer']}{src}) {segs[r['segment_id']]['text']}")
            qb.append("")
    (OUT_PRIVATE / "quote-bank.md").write_text("\n".join(qb), encoding="utf-8")

    # evidence matrix
    mx = ["# Evidence matrix (PRIVATE: who supports which theme)", "",
          "Number = coded answers. Blank = not raised. For the paper appendix.", "",
          "| Theme | " + " | ".join(MEMBERS) + " | Members |", "|---|" + ":-:|" * 5 + ":-:|"]
    per = defaultdict(Counter)
    for r in codes:
        per[concepts[r["concept"]]["theme_id"]][r["segment_id"][0]] += 1
    for tid in sorted(themes):
        row = [str(per[tid][m]) if per[tid][m] else "" for m in MEMBERS]
        mx.append(f"| {themes[tid]['name']} | " + " | ".join(row) + f" | {len(themes[tid]['members'])}/5 |")
    mx += ["", "## Links per member", "", "| Link | Member | Practice | Change | Evidence | Note |", "|---|:-:|---|---|---|---|"]
    for k in links:
        mx.append(f"| {k['link_id']} | {k['member']} | {k['from_key']} | {k['to_key']} | {k['evidence']} | {k['note']} |")
    (OUT_PRIVATE / "evidence-matrix.md").write_text("\n".join(mx), encoding="utf-8")

    # quote table for the paper
    if quotes:
        qt = ["# Table 2. Representative quotes (PRIVATE until it goes into the paper)", "",
              "| Dimension | Theme | Quote | Member | Turn |", "|---|---|---|:-:|:-:|"]
        for q in quotes:
            t = themes[q["theme_id"]]
            qt.append(f"| {c['dims'][t['dim']]} | {t['name']} | \u201c{q['excerpt']}\u201d | Person {q['segment_id'][0]} | {q['segment_id']} |")
        (OUT_PRIVATE / "table-2-quotes.md").write_text("\n".join(qt), encoding="utf-8")

    # sample table for Section 3
    spath = PRIV / "coding" / "sample.csv"
    if spath.exists():
        st = ["# Table 1. Sample (PRIVATE until it goes into the paper)", "",
              "| Member | Background | Joined the programme | Idea at start | Interview | Length (min) | Transcription |",
              "|:-:|---|---|:-:|---|:-:|---|"]
        for r in read(spath):
            st.append(f"| Person {r['member']} | {r['background']} | {r['joined']} | {r['idea_at_start']} | {r['date']} | {r['length_min']} | {r['transcription']} |")
        st += ["", "All interviews online, in English, semi-structured, one interviewer per interview; none conducted by the insider author."]
        (OUT_PRIVATE / "table-1-sample.md").write_text("\n".join(st), encoding="utf-8")


# ---------------------------------------------------------------- results pack (private, for the team)
def md_to_html(md, svg_dir):
    """Just enough Markdown for our own generated files: headings, tables, images, lists, paragraphs."""
    import re
    def inline(s):
        s = esc(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        return re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", s)
    out, table, para = [], [], []
    def flush():
        if table:
            rows = [r.strip().strip("|").split("|") for r in table if not re.match(r"^\|[\s:|-]+\|$", r.strip())]
            out.append("<table><tr>" + "".join(f"<th>{inline(x.strip())}</th>" for x in rows[0]) + "</tr>"
                       + "".join("<tr>" + "".join(f"<td>{inline(x.strip())}</td>" for x in r) + "</tr>" for r in rows[1:]) + "</table>")
            table.clear()
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
    for line in md.splitlines():
        img = re.match(r"!\[.*?\]\((.+?\.svg)\)", line.strip())
        if line.startswith("|"):
            if para: flush()
            table.append(line)
            continue
        flush()
        if img:
            out.append(f'<div class="fig">{(svg_dir / img.group(1)).read_text(encoding="utf-8")}</div>')
        elif line.startswith("#"):
            n = len(line) - len(line.lstrip("#"))
            out.append(f"<h{n}>{inline(line.lstrip('#').strip())}</h{n}>")
        elif re.match(r"^(\d+\.|-) ", line):
            out.append(f"<p class='li'>{inline(line)}</p>")
        elif line.strip():
            para.append(line.strip())
    flush()
    return "\n".join(out)


def results_pack():
    parts = []
    for name, base in [("README.md", OUT_PUBLIC), ("table-1-sample.md", OUT_PRIVATE),
                       ("table-2-quotes.md", OUT_PRIVATE), ("evidence-matrix.md", OUT_PRIVATE)]:
        p = base / name
        if p.exists():
            parts.append(md_to_html(p.read_text(encoding="utf-8"), OUT_PUBLIC))
    css = ("body{font-family:Helvetica,Arial,sans-serif;font-size:11pt;color:#1a1a1a;max-width:1100px;margin:24px auto;padding:0 16px}"
           "h1{font-size:18pt;margin-top:28px;border-bottom:2px solid #1a1a1a;padding-bottom:4px}h2{font-size:14pt;margin-top:22px}"
           "table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:8px 0 14px}th{text-align:left;border-bottom:1.5px solid #1a1a1a;padding:4px 6px}"
           "td{border-bottom:1px solid #ddd;padding:4px 6px;vertical-align:top}.fig svg{width:100%;height:auto}.li{margin:4px 0 4px 12px}"
           ".banner{background:#fdecec;border:1px solid #b03a3a;padding:8px 12px;font-weight:bold}"
           "@media print{h1{page-break-before:always}h1:first-of-type{page-break-before:avoid}tr,.fig{page-break-inside:avoid}}")
    doc = (f"<!doctype html><html><head><meta charset='utf-8'><title>Section 4 results pack</title><style>{css}</style></head><body>"
           "<p class='banner'>CONFIDENTIAL: verbatim interview quotes. For the research team and supervisor only. Do not upload or forward.</p>"
           + "\n".join(parts) + "</body></html>")
    path = OUT_PRIVATE / "results-pack.html"
    path.write_text(doc, encoding="utf-8")
    return path


def main():
    concepts, segs, codes, links, rules, quotes = load()
    c = count(concepts, segs, codes, links, rules)
    OUT_PUBLIC.mkdir(parents=True, exist_ok=True)
    (OUT_PUBLIC / "figure-1-data-structure.svg").write_text(figure_1(concepts, c), encoding="utf-8")
    (OUT_PUBLIC / "figure-2-model.svg").write_text(figure_2(concepts, c), encoding="utf-8")
    (OUT_PUBLIC / "README.md").write_text(tables_md(concepts, c, rules), encoding="utf-8")
    private_outputs(concepts, segs, codes, links, quotes, c)
    pack = results_pack()
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if chrome.exists():  # optional PDF; throwaway profile and mock keychain, so no Keychain prompt
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([str(chrome), "--headless=new", "--disable-gpu", "--use-mock-keychain",
                            "--password-store=basic", "--no-first-run", f"--user-data-dir={prof}",
                            "--no-pdf-header-footer", f"--print-to-pdf={pack.with_suffix('.pdf')}",
                            pack.as_uri()], capture_output=True, timeout=120)

    member_turns = sum(1 for s in segs.values() if s["role"] == "member")
    coded = len({r["segment_id"] for r in codes})
    print(f"{len(codes)} codes on {coded} of {member_turns} member turns; "
          f"{len(concepts)} concepts, {len(c['themes'])} themes, {len(c['dims'])} dimensions; "
          f"{len(links)} links; {len(quotes)} quotes picked")
    for tid in sorted(c["themes"]):
        t = c["themes"][tid]
        print(f"  {tid} {t['level']:<9} {len(t['members'])}/5 {''.join(sorted(t['members'])):<5} {len(t['turns']):>3} turns  {t['name']}")
    print("  learning sources:", {m: dict(c["source"][m]) for m in MEMBERS})
    print("  rules:", {r: "".join(sorted(ms)) for r, ms in sorted(c["rule_members"].items())})


if __name__ == "__main__":
    main()
