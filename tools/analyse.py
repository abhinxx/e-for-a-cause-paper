"""Turn the coded interviews into the Section 4 figures and tables.

Reads (all local):
    analysis/codebook.csv         37 concepts -> themes -> dimensions (public)
    analysis/rules.csv            the unwritten rules members describe (public)
    private/coding/segments.csv   every turn of the five interviews (private, verbatim)
    private/coding/codes.csv      one row per code given to a member turn (private)
    private/coding/stories.csv    one row per way of coping a member describes, with its source (private)
    private/coding/quotes.csv     quotes picked for the paper, with where each is used (private)
    private/coding/sample.csv     the sample table (private)

Writes, public (labels and counts only, no quotes, no backgrounds):
    analysis/output/figure-1-data-structure.svg
    analysis/output/figure-2-model.svg
    analysis/output/README.md               Tables A to D, ready to copy into the paper

Writes, private (verbatim, stays on this computer):
    private/output/table-1-sample.md         paper Table 1
    private/output/table-2-quotes.md         paper Table 2, plus quotes for the running text
    private/output/table-b-evidence.md       every story behind Table B, in the member's words
    private/output/appendix-theme-grid.md    member-by-theme grid for the appendix
    private/output/quote-bank.md             every coded turn, by concept
    private/output/audio-check.md            quotes per interview, for the interviewers' audio check
    private/output/second-reader-sheet.html  blind check of 20 stories for Franka or Tanja
    private/coding/second-reader-key.csv     which sheet number is which story (do not share)
    private/output/results-pack.html/.pdf    everything above in one file for the team

What the numbers mean: how many of the five members said something. That is
bookkeeping, not statistics. With five interviews, a count only shows whether
something is one person's view or shared.

Usage: python3 tools/analyse.py        (standard library only)
"""
import csv
import html
import random
import sys
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIV = ROOT / "private"
OUT_PUBLIC = ROOT / "analysis" / "output"
OUT_PRIVATE = PRIV / "output"
MEMBERS = "ABCDE"
MAIN_DIMS = ("D1", "D2", "D3", "D4")          # shown in Figure 1
SOURCES = {  # story source -> column title (order = column order in Table B)
    "before": "Brought from before or outside",
    "community": "Credited to the community",
    "both": "Community and something else",
    "unstated": "No source named",
}
PRACTICE_THEME = {"calibrate": "T03", "knowhow": "T04", "sounding": "T05", "general": None}
CHANGE_THEME = {  # story -> theme of the changed way of coping (author's reading, see stories.csv)
    "A3": "T14", "A4": "T14", "C3": "T13", "C4": "T15", "C5": "T12", "D6": "T12",
    "D7": "T15", "D8": "T14", "D9": "T12", "E3": "T15", "E4": "T14",
}
MECHANISM = {  # interpretive labels for Figure 2 and Table C (the author's reading of the stories)
    "T03": "peers' weekly progress resets what seems achievable and how fast",
    "T04": "methods are passed on when members ask specific questions",
    "T05": "doubt becomes normal and can be said out loud",
}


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
    seg_rows = read(PRIV / "coding" / "segments.csv")
    segs = {s["segment_id"]: s for s in seg_rows}
    codes = read(PRIV / "coding" / "codes.csv")
    stories = read(PRIV / "coding" / "stories.csv")
    rules = read(ROOT / "analysis" / "rules.csv")
    quotes = read(PRIV / "coding" / "quotes.csv")
    themes_known = {c["theme_id"] for c in book}

    errors = []
    for c in codes:
        s = segs.get(c["segment_id"])
        if s is None:
            errors.append(f"code on unknown turn {c['segment_id']}")
        elif s["role"] != "member":
            errors.append(f"code on an interviewer turn {c['segment_id']}")
        if c["concept"] not in concepts:
            errors.append(f"unknown concept {c['concept']} on {c['segment_id']}")
    for st in stories:
        if st["source"] not in SOURCES:
            errors.append(f"story {st['story_id']}: unknown source {st['source']!r}")
        if st["source"] in ("community", "both"):
            if st["practice"] not in PRACTICE_THEME:
                errors.append(f"story {st['story_id']}: a community story needs a practice")
            if st["story_id"] not in CHANGE_THEME:
                errors.append(f"story {st['story_id']}: a community story needs a CHANGE_THEME entry")
        for seg in st["segments"].split(";"):
            s = segs.get(seg)
            if s is None or s["role"] != "member" or seg[0] != st["member"]:
                errors.append(f"story {st['story_id']} cites {seg}, not a turn of member {st['member']}")
    for q in quotes:  # every piece between "..." must appear in the turn, in order
        if q["theme_id"] not in themes_known:
            errors.append(f"quote {q['segment_id']} has unknown theme {q['theme_id']}")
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
    return dict(concepts=concepts, segs=segs, order=[s["segment_id"] for s in seg_rows], codes=codes,
                stories=stories, rules=rules, quotes=quotes, sample=read(PRIV / "coding" / "sample.csv"))


# ---------------------------------------------------------------- counting
def count(d):
    concepts, codes = d["concepts"], d["codes"]
    themes, dims = {}, {}
    for c in concepts.values():
        t = themes.setdefault(c["theme_id"], {"name": c["theme"], "dim": c["dimension_id"],
                                              "concepts": [], "members": set(), "turns": set()})
        t["concepts"].append(c["key"])
        dims[c["dimension_id"]] = c["dimension"]
    for c in codes:
        t = themes[concepts[c["concept"]]["theme_id"]]
        t["members"].add(c["segment_id"][0])
        t["turns"].add(c["segment_id"])

    rule_members = defaultdict(set)
    for c in codes:
        if c["rule"]:
            rule_members[c["rule"]].add(c["segment_id"][0])

    for tid, t in themes.items():  # result level, rules in analysis/how-we-code.md
        n = len(t["members"])
        t["level"] = ("contrast" if tid.startswith("X") else "context" if tid.startswith("S")
                      else "main" if n >= 4 else "supporting" if n >= 2 else "contrast")

    table_b = defaultdict(Counter)
    for st in d["stories"]:
        table_b[st["member"]][st["source"]] += 1
    credited = [st for st in d["stories"] if st["source"] in ("community", "both")]
    pairs = defaultdict(lambda: {"members": set(), "stories": []})
    for st in credited:
        key = (PRACTICE_THEME[st["practice"]], CHANGE_THEME[st["story_id"]])
        pairs[key]["members"].add(st["member"])
        pairs[key]["stories"].append(st["story_id"])
    return dict(themes=themes, dims=dims, rule_members=rule_members, table_b=table_b,
                credited=credited, pairs=pairs)


# ---------------------------------------------------------------- SVG helpers
FONT = "Helvetica, Arial, sans-serif"


def esc(s):
    return html.escape(s, quote=True)


def text_block(x, y, lines, size=12.0, weight="normal", anchor="start", fill="#1a1a1a", lh=None, style="normal"):
    lh = lh or round(size * 1.3)
    out = [f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
           f'font-style="{style}" fill="{fill}" text-anchor="{anchor}">']
    for i, line in enumerate(lines):
        out.append(f'<tspan x="{x}" dy="{0 if i == 0 else lh}">{esc(line)}</tspan>')
    out.append("</text>")
    return "".join(out)


def wrap(s, width):
    return textwrap.wrap(s, width) or [""]


def svg_open(W, H):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>']


# ---------------------------------------------------------------- Figure 1
def figure_1(d, c):
    """Gioia data structure, sized for a full-width A4 figure (about 7 pt text at 16 cm)."""
    concepts, themes, dims = d["concepts"], c["themes"], c["dims"]
    W = 740
    X1, W1 = 8, 262      # first-order concepts
    X2, W2 = 300, 250    # second-order themes
    X3, W3 = 580, 152    # aggregate dimensions
    y, parts = 58, []
    for did in MAIN_DIMS:
        dim_top = y
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            t, th_top = themes[tid], y
            for key in t["concepts"]:
                label = concepts[key]["concept"].strip('"')
                parts.append(f'<rect x="{X1}" y="{y}" width="{W1}" height="20" rx="3" fill="#ffffff" stroke="#b9b9b9"/>')
                parts.append(text_block(X1 + 8, y + 14, [f"\u201c{label}\u201d"], 12, style="italic"))
                parts.append(f'<line x1="{X1 + W1}" y1="{y + 10}" x2="{X2}" y2="{y + 10}" stroke="#9a9a9a"/>')
                y += 24
            th_h = y - 4 - th_top
            tl = wrap(t["name"], 34)
            need = 15 * len(tl) + 10
            if th_h < need:
                y += need - th_h
                th_h = need
            ty = th_top + th_h / 2 - (15 * len(tl)) / 2 + 11
            parts.append(f'<rect x="{X2}" y="{th_top}" width="{W2}" height="{th_h}" rx="4" fill="#f4f4f4" stroke="#333" stroke-width="1.3"/>')
            parts.append(text_block(X2 + 10, ty, tl, 12.5, "bold", lh=15))
            parts.append(f'<line x1="{X2 + W2}" y1="{th_top + th_h / 2}" x2="{X3}" y2="{th_top + th_h / 2}" stroke="#555" stroke-width="1.1"/>')
            y += 8
        dim_h = y - 8 - dim_top
        dl = wrap(dims[did], 17)
        dy = dim_top + dim_h / 2 - (len(dl) * 17) / 2 + 12
        parts.append(f'<rect x="{X3}" y="{dim_top}" width="{W3}" height="{dim_h}" rx="5" fill="#e6eefc" stroke="#2f5fbf" stroke-width="1.6"/>')
        parts.append(text_block(X3 + W3 / 2, dy, dl, 13.5, "bold", "middle", "#173a80", 17))
        y += 12
    head = svg_open(W, y) + [
        text_block(X1, 22, ["First-order concepts"], 13.5, "bold"),
        text_block(X1, 40, ["members' own words"], 11.5, fill="#6b6b6b"),
        text_block(X2, 22, ["Second-order themes"], 13.5, "bold"),
        text_block(X3, 22, ["Aggregate dimensions"], 13.5, "bold"),
    ]
    return "\n".join(head + parts + ["</svg>"])


# ---------------------------------------------------------------- Figure 2
def figure_2(d, c):
    """Tentative model: mechanisms, not counts. The blue lines come from the stories (Table C)."""
    themes = c["themes"]
    W, XL, XR, BW = 740, 8, 432, 300
    parts = []

    def frame(x, y, w, h, fill, stroke, dash=""):
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dd}/>'

    def list_box(x, y, title, items, fill, stroke, tfill="#1a1a1a", dash=""):
        lines = []
        for it in items:
            for i, l in enumerate(wrap(it, 44)):
                lines.append(("\u2022 " if i == 0 else "   ") + l)
        h = 34 + 15 * len(lines) + 8
        parts.append(frame(x, y, BW, h, fill, stroke, dash))
        parts.append(text_block(x + 12, y + 21, [title], 13.5, "bold", fill=tfill))
        parts.append(text_block(x + 12, y + 41, lines, 12, lh=15))
        return h

    defs = ('<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>'
            '<marker id="b" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#2f5fbf"/></marker>'
            '<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#8a8a8a"/></marker></defs>')

    top = 10
    h_unc = list_box(XL, top, "Facing uncertainty", [themes["T01"]["name"], themes["T02"]["name"]], "#ffffff", "#333")
    h_fnd = list_box(XR, top, "Foundations from earlier life",
                     ["Coping from jobs, research, sport and earlier ventures", "Little of it from university courses"],
                     "#fafafa", "#8a8a8a", dash="6 4")
    mid = top + max(h_unc, h_fnd) + 60

    left_y, right_y, y = {}, {}, mid
    parts.append(text_block(XL, y - 9, ["Community practices: how members learn"], 13.5, "bold", fill="#173a80"))
    for tid in ("T03", "T04", "T05"):
        name = wrap(themes[tid]["name"], 40)
        mech = wrap("works by: " + MECHANISM[tid], 46)
        h = 12 + 15 * len(name) + 14 * len(mech) + 8
        parts.append(frame(XL, y, BW, h, "#e6eefc", "#2f5fbf"))
        parts.append(text_block(XL + 12, y + 19, name, 12.5, "bold", lh=15))
        parts.append(text_block(XL + 12, y + 19 + 15 * len(name) + 2, mech, 11.5, style="italic", fill="#173a80", lh=14))
        left_y[tid] = y + h / 2
        y += h + 10
    left_bottom = y - 10
    y = mid
    parts.append(text_block(XR, y - 9, ["Changed ways of coping"], 13.5, "bold"))
    slots = ("T12", "T13", "T14", "T15")
    each = (left_bottom - mid - 10 * (len(slots) - 1)) / len(slots)
    for tid in slots:
        name = wrap(themes[tid]["name"], 40)
        parts.append(frame(XR, y, BW, each, "#ffffff", "#333"))
        parts.append(text_block(XR + 12, y + each / 2 - 15 * (len(name) - 1) / 2 + 4, name, 12.5, "bold", lh=15))
        right_y[tid] = y + each / 2
        y += each + 10
    for (p, ch) in sorted(k for k in c["pairs"] if k[0]):
        parts.append(f'<line x1="{XL + BW}" y1="{left_y[p]}" x2="{XR - 3}" y2="{right_y[ch]}" '
                     f'stroke="#2f5fbf" stroke-width="1.6" marker-end="url(#b)"/>')

    parts.append(f'<line x1="{XL + BW / 2}" y1="{top + h_unc + 2}" x2="{XL + BW / 2}" y2="{mid - 28}" stroke="#333" stroke-width="1.6" marker-end="url(#a)"/>')
    parts.append(text_block(XL + BW / 2 + 8, top + h_unc + 21, ["members turn to peers and coaches"], 11.5, fill="#444", style="italic"))
    parts.append(f'<line x1="{XR + BW / 2}" y1="{top + h_fnd + 2}" x2="{XR + BW / 2}" y2="{mid - 28}" stroke="#8a8a8a" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#g)"/>')
    parts.append(text_block(XR + BW / 2 - 8, top + h_fnd + 21, ["members build on these"], 11.5, anchor="end", fill="#6b6b6b", style="italic"))

    low = left_bottom + 56
    h_rules = list_box(XL, low, "Unwritten rules", [themes[t]["name"] for t in ("T07", "T08", "T09")],
                       "#fff6e5", "#b7791f", "#7a4d06")
    h_cost = list_box(XR, low, "Costs", ["No room for a break", "Fear of falling behind", "Disillusion with the start-up scene"],
                      "#fdecec", "#b03a3a", "#7a1f1f")
    parts.append(f'<line x1="{XL + BW / 2}" y1="{low - 2}" x2="{XL + BW / 2}" y2="{left_bottom + 4}" stroke="#b7791f" stroke-width="1.6" marker-end="url(#a)"/>')
    parts.append(text_block(XL + BW / 2 + 8, low - 22, ["shape the practices"], 11.5, fill="#7a4d06", style="italic"))
    yc = low + min(h_rules, h_cost) / 2
    parts.append(f'<line x1="{XL + BW}" y1="{yc}" x2="{XR - 3}" y2="{yc}" stroke="#b03a3a" stroke-width="1.6" marker-end="url(#a)"/>')
    parts.append(text_block((XL + BW + XR) / 2, yc - 8, ["bring"], 11.5, anchor="middle", fill="#7a1f1f", style="italic"))

    bottom = low + max(h_rules, h_cost) + 18
    notes = ["Blue lines: at least one member credits this practice with this change, in the same story (Table C).",
             "Contrast: for some members the support did not reach them (Section 4.2).",
             "Tentative model from five retrospective interviews. It shows links members describe, not tested causes."]
    parts.append(text_block(XL, bottom + 6, notes, 11, fill="#6b6b6b", lh=14))
    return "\n".join(svg_open(W, bottom + 6 + 14 * len(notes)) + [defs] + parts + ["</svg>"])


# ---------------------------------------------------------------- tables (public)
def tables_md(d, c):
    themes, dims, tb = c["themes"], c["dims"], c["table_b"]
    out = ["# Section 4: figures and tables, ready for the paper", "",
           "Generated by `tools/analyse.py` from the coded interviews. Do not edit by hand; rerun the script. "
           "What the results mean in words: [`../findings.md`](../findings.md). Who does what: [`../../TEAM-GUIDE.md`](../../TEAM-GUIDE.md).", "",
           "**This page shows labels and counts only.** Quotes, backgrounds and who-said-what stay off GitHub "
           "(participants were promised confidentiality). \"4 of 5\" always means four of the five members.", "",
           "| In the paper | On this page | Where it goes |", "|---|---|---|",
           "| Figure 1. Data structure | Figure 1 | Start of Section 4 |",
           "| Figure 2. Tentative model | Figure 2 | End of Section 4 |",
           "| Table 3. Where members locate the source of their coping | Table B | Section 4.4 |",
           "| Table 4. What members credit the community with | Table C | Section 4.2 |",
           "| Table 5. Unwritten rules | Table D | Section 4.3; Tanja fills the last column |",
           "| Appendix A. Themes and how widely they are shared | Table A | Appendix |",
           "| Table 1. Sample; Table 2. Representative quotes | private results pack | Sections 3 and 4 |", "",
           "## Figure 1. Data structure", "",
           "Read left to right: members' own words (left) are grouped into themes (middle), and themes into four dimensions (right). "
           "Themes raised by one member only are not in the figure; they are reported as contrasts in the text.", "",
           "![Figure 1. Data structure](figure-1-data-structure.svg)", "",
           "## Figure 2. Tentative model", "",
           "![Figure 2. Tentative model](figure-2-model.svg)", ""]

    out += ["## Table B. Where members locate the source of their coping", "",
            "| Member | " + " | ".join(SOURCES.values()) + " | Stories |", "|:-:|" + ":-:|" * (len(SOURCES) + 1)]
    tot = Counter()
    for m in MEMBERS:
        tot.update(tb[m])
        out.append(f"| {m} | " + " | ".join(str(tb[m][s]) for s in SOURCES) + f" | {sum(tb[m].values())} |")
    out.append("| **All stories** | " + " | ".join(f"**{tot[s]}**" for s in SOURCES) + f" | **{sum(tot.values())}** |")
    out.append("| **Members (of 5)** | " + " | ".join(f"**{sum(1 for m in MEMBERS if tb[m][s])}**" for s in SOURCES) + " | |")
    cr = c["credited"]
    kinds, asked = Counter(s["kind"] for s in cr), Counter(s["prompted"] for s in cr)
    n_cred = sum(1 for m in MEMBERS if tb[m]["community"] + tb[m]["both"])
    out += ["", "*How to read it.* One **story** is one way of coping a member describes, counted once even if they return to it "
            "in several answers. The column is where the member themself places its source, in the same story. When unclear, "
            "the story goes to the weaker column. Rules: [`../how-we-code.md`](../how-we-code.md).", "",
            f"*What it shows.* All five members bring coping from before. {n_cred} of 5 credit the community with at least one change "
            f"({len(cr)} stories). Of these {len(cr)}: {kinds['lasting']} describe acting differently now and {kinds['eased']} describe doubt "
            f"feeling easier; {asked['no']} were told unprompted and {asked['partly'] + asked['yes']} followed a question that mentioned the programme.", "",
            "*What it does not show.* That the community caused the change. These are members' own accounts, one month in, sorted by one coder. "
            "A second author sorts 20 of the stories blind before the paper is final (TEAM-GUIDE, task 2).", ""]

    pname = {None: "The programme in general"}
    pname.update({t: themes[t]["name"] for t in ("T03", "T04", "T05")})
    out += ["## Table C. What members credit the community with", "",
            "| Community practice | How it works (our reading) | Change in coping | Members |", "|---|---|---|:-:|"]
    for (p, ch), v in sorted(c["pairs"].items(), key=lambda x: (x[0][0] or "T99", x[0][1])):
        out.append(f"| {pname[p]} | {MECHANISM.get(p, 'not specified by the member')} | {themes[ch]['name']} | {', '.join(sorted(v['members']))} |")
    out += ["", "Only stories from the two community columns of Table B. Letters are the anonymised members (Person A to E).", ""]

    out += ["## Table D. Unwritten rules", "",
            "| Unwritten rule, as members describe it | Members (of 5) | In the official E-Lab material? |", "|---|:-:|---|"]
    single = []
    for r in sorted(d["rules"], key=lambda r: (-len(c["rule_members"][r["rule_id"]]), r["rule_id"])):
        n = len(c["rule_members"][r["rule_id"]])
        if n >= 2:
            out.append(f"| {r['rule']} | {n} | *Tanja: yes / partly / no, with source* |")
        elif n == 1:
            single.append(r["rule"])
    out += ["", "A rule belongs to the hidden curriculum only if at least two members describe it **and** the official material does not state it. "
            f"Described by one member only (a contrast at most): {'; '.join(single)}.", ""]

    out += ["## Table A. Themes and how widely they are shared (appendix)", "",
            "| Dimension | Theme | Members (of 5) | Level |", "|---|---|:-:|---|"]
    for did in sorted(dims):
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            t = themes[tid]
            out.append(f"| {dims[did]} | {t['name']} | {len(t['members'])} | {t['level']} |")
    out += ["", "*Level*: main = at least 4 of 5 members; supporting = 2 or 3; contrast = 1 member, text only; context = Section 3. "
            "A theme being mentioned is not the same as members crediting it with a change; for that, see Table C.", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- private outputs
def prev_question(d, seg_id):
    i = d["order"].index(seg_id) - 1
    while i >= 0 and d["segs"][d["order"][i]]["role"] != "interviewer":
        i -= 1
    return d["segs"][d["order"][i]]["text"] if i >= 0 else ""


def private_outputs(d, c):
    concepts, segs, codes, themes = d["concepts"], d["segs"], d["codes"], c["themes"]
    OUT_PRIVATE.mkdir(parents=True, exist_ok=True)

    st = ["# Table 1. Sample", "",
          "| Member | Background | Interview date | Length (min) | Transcription |", "|:-:|---|---|:-:|---|"]
    for r in d["sample"]:  # broad background only: joining mode, idea and exact degree together identify members
        st.append(f"| Person {r['member']} | {r['background_broad']} | {r['date']} | {r['length_min']} | {r['transcription']} |")
    st += ["", "*Note.* Joining mode and whether members had an idea are reported in aggregate in the text, not per person, "
           "because together with the background they identify members within the batch. "
           "All interviews online, in English, semi-structured, about one month into the programme. "
           "[Confirm who interviewed C, D and E, and that the insider author conducted none. Fill in E's date and length.]"]
    (OUT_PRIVATE / "table-1-sample.md").write_text("\n".join(st), encoding="utf-8")

    ac = ["# Audio check: quotes used in the paper", "",
          "For each quote, listen at the time given (A and B) or find the turn in the transcript, then write OK or the correct words.", ""]
    for m in MEMBERS:
        qs = sorted({q["segment_id"]: q for q in d["quotes"] if q["segment_id"][0] == m and not q["use"].startswith("no")}.values(),
                    key=lambda q: d["order"].index(q["segment_id"]))
        ac += [f"## Interview {m} ({len(qs)} quotes)", "", "| Turn | Time | Quote | OK / correction |", "|:-:|:-:|---|---|"]
        ac += [f"| {q['segment_id']} | {segs[q['segment_id']]['time'] or '-'} | \u201c{q['excerpt']}\u201d | |" for q in qs]
        ac.append("")
    (OUT_PRIVATE / "audio-check.md").write_text("\n".join(ac), encoding="utf-8")

    by_theme = defaultdict(list)
    for q in d["quotes"]:
        by_theme[q["theme_id"]].append(q)
    qt = ["# Table 2. Representative quotes", "", "| Theme | Representative quotes |", "|---|---|"]
    for did in MAIN_DIMS:
        qt.append(f"| **{c['dims'][did]}** | |")
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            cell = "<br>".join(f"\u201c{q['excerpt']}\u201d (Person {q['segment_id'][0]})" for q in by_theme[tid] if q["use"] == "table")
            qt.append(f"| {themes[tid]['name']} | {cell} |")
    qt += ["", "## Quotes for the running text (not in the table)", "", "| Theme | Quote | Member | Turn |", "|---|---|:-:|:-:|"]
    for q in d["quotes"]:
        if q["use"] in ("text", "section 3"):
            qt.append(f"| {themes[q['theme_id']]['name']} | \u201c{q['excerpt']}\u201d | Person {q['segment_id'][0]} | {q['segment_id']} |")
    qt += ["", "## Quotes not to use", "", "| Quote | Turn | Why not |", "|---|:-:|---|"]
    for q in d["quotes"]:
        if q["use"].startswith("no"):
            qt.append(f"| \u201c{q['excerpt'][:80]}\u2026\u201d | {q['segment_id']} | {q['use'][3:].strip()} |")
    qt += ["", "The script checks every quote against the transcript. **Not yet checked against the audio** (interviewers)."]
    (OUT_PRIVATE / "table-2-quotes.md").write_text("\n".join(qt), encoding="utf-8")

    ev = ["# Evidence behind Table B: every story, in the member's words", "",
          "*Asked about the programme?* = whether the interviewer's question before it mentioned the programme.", ""]
    for s in d["stories"]:
        ev += [f"## {s['story_id']} (Person {s['member']}): {s['way_of_coping']}", "",
               f"- **Source:** {SOURCES[s['source']]}" + (f" ({s['named_source']})" if s["named_source"] else ""),
               f"- **Kind:** {s['kind']}; **asked about the programme?** {s['prompted']}" + (f"; **practice:** {s['practice']}" if s["practice"] else "")]
        if s["note"]:
            ev.append(f"- **Note:** {s['note']}")
        ev.append("")
        for seg in s["segments"].split(";"):
            ev += [f"> **{seg}** {segs[seg]['text']}", ">"]
        ev.append("")
    (OUT_PRIVATE / "table-b-evidence.md").write_text("\n".join(ev), encoding="utf-8")

    gr = ["# Appendix B. Themes by member", "", "\u2713 = the member raised the theme.", "",
          "| Theme | " + " | ".join(MEMBERS) + " |", "|---|" + ":-:|" * 5]
    for did in sorted(c["dims"]):
        gr.append(f"| **{c['dims'][did]}** |" + " |" * 5)
        for tid in sorted(t for t in themes if themes[t]["dim"] == did):
            gr.append(f"| {themes[tid]['name']} | " + " | ".join("\u2713" if m in themes[tid]["members"] else "" for m in MEMBERS) + " |")
    (OUT_PRIVATE / "appendix-theme-grid.md").write_text("\n".join(gr), encoding="utf-8")

    by_concept = defaultdict(list)
    for r in codes:
        by_concept[r["concept"]].append(r)
    qb = ["# Quote bank (PRIVATE: verbatim, never commit)", ""]
    for tid in sorted(themes):
        t = themes[tid]
        qb += [f"## {tid} {t['name']} ({len(t['members'])} of 5)", ""]
        for key in t["concepts"]:
            qb += [f"### {concepts[key]['concept']}", ""]
            qb += [f"- **{r['segment_id']}** ({r['layer']}) {segs[r['segment_id']]['text']}" for r in by_concept[key]]
            qb.append("")
    (OUT_PRIVATE / "quote-bank.md").write_text("\n".join(qb), encoding="utf-8")
    second_reader(d)


# ---------------------------------------------------------------- blind second-reader sheet
CHOICES = [("before", "Brought from before or outside"), ("community", "Credited to the community"),
           ("both", "Community and something else"), ("unstated", "No source named")]
CHOICE_HELP = [
    "The member says this way of coping comes from before the programme or from outside it (a job, research, sport, family, "
    "earlier start-ups), or says the programme did not change it.",
    "The member names something in the programme (peers, coaches, workshops, the reference group) as where it came from "
    "or what changed it, in the same story.",
    "The member names both: something in the programme and something outside it.",
    "The member describes the way of coping but does not say where it comes from.",
]
SHEET_JS = """
const KEY='efac-second-reader';
const saved=JSON.parse(localStorage.getItem(KEY)||'{}');
document.querySelectorAll('input[type=radio]').forEach(r=>{if(saved[r.name]===r.value)r.checked=true;
  r.addEventListener('change',()=>{saved[r.name]=r.value;localStorage.setItem(KEY,JSON.stringify(saved));});});
document.querySelectorAll('.note').forEach(n=>{n.value=saved['note-'+n.dataset.for]||'';
  n.addEventListener('input',()=>{saved['note-'+n.dataset.for]=n.value;localStorage.setItem(KEY,JSON.stringify(saved));});});
function collect(){const out=[];const missing=[];
  document.querySelectorAll('.card').forEach(c=>{const v=(c.querySelector('input[type=radio]:checked')||{}).value;
    if(!v)missing.push(c.id);out.push(c.id+'; '+(v||'MISSING')+'; '+c.querySelector('.note').value.replace(/[\\n;]/g,' '));});
  const box=document.getElementById('out');box.value='second reader: '+document.getElementById('who').value+'\\n'+out.join('\\n');
  box.select();try{navigator.clipboard.writeText(box.value);}catch(e){}
  document.getElementById('msg').textContent=missing.length?('Still open: '+missing.join(', ')):'Copied. Paste it into a message to Abhinav.';}
"""


def second_reader(d):
    """20 of the 32 stories, unlabelled and shuffled: all 11 that credit the community (the claim that matters most),
    the 4 hardest tie-breaks, and one 'before' story per member."""
    ids = [s["story_id"] for s in d["stories"] if s["source"] in ("community", "both")]
    ids += ["A6", "C7", "D10", "D12", "A1", "B1", "C2", "D3", "E2"]
    by_id = {s["story_id"]: s for s in d["stories"]}
    pick = [by_id[i] for i in ids]
    random.Random(20261208).shuffle(pick)
    key = [{"sheet_no": f"R{i:02d}", "story_id": s["story_id"], "first_coder": s["source"]} for i, s in enumerate(pick, 1)]
    with (PRIV / "coding" / "second-reader-key.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sheet_no", "story_id", "first_coder"], lineterminator="\n")
        w.writeheader()
        w.writerows(key)
    cards = []
    for k, s in zip(key, pick):
        turns = "".join(f"<p class='q'><b>Interviewer:</b> {esc(prev_question(d, seg))}</p>"
                        f"<p class='a'><b>Person {s['member']}:</b> {esc(d['segs'][seg]['text'])}</p>" for seg in s["segments"].split(";"))
        opts = "".join(f"<label><input type='radio' name='{k['sheet_no']}' value='{v}'> {esc(t)}</label>" for v, t in CHOICES)
        cards.append(f"<section class='card' id='{k['sheet_no']}'><h2>{k['sheet_no']}</h2>"
                     f"<p class='what'><b>The way of coping:</b> {esc(s['way_of_coping'])}</p>{turns}"
                     f"<div class='opts'>{opts}</div><input class='note' data-for='{k['sheet_no']}' placeholder='Optional: why, in a few words'></section>")
    css = ("body{font-family:Helvetica,Arial,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#1a1a1a;line-height:1.45}"
           ".rules{background:#f4f7fd;border:1px solid #2f5fbf;padding:12px 16px;border-radius:6px}"
           ".rules td{vertical-align:top;padding:4px 8px;border-bottom:1px solid #dde}"
           ".card{border:1px solid #ccc;border-radius:6px;padding:10px 16px;margin:18px 0}.card h2{margin:4px 0;font-size:15pt}"
           ".q{color:#555;font-size:10.5pt;margin:8px 0 2px}.a{margin:2px 0 8px}.what{background:#fff6e5;padding:4px 8px}"
           ".opts label{display:block;padding:3px 0;cursor:pointer}.note{width:100%;padding:5px;margin-top:6px}"
           "button{font-size:12pt;padding:8px 14px;margin:10px 0}textarea{width:100%;height:220px}"
           ".warn{background:#fdecec;border:1px solid #b03a3a;padding:8px 12px;font-weight:bold}")
    rules = "".join(f"<tr><td><b>{esc(t)}</b></td><td>{esc(h)}</td></tr>" for (_, t), h in zip(CHOICES, CHOICE_HELP))
    doc = (f"<!doctype html><html><head><meta charset='utf-8'><title>Second-reader check</title><style>{css}</style></head><body>"
           "<p class='warn'>CONFIDENTIAL: interview quotes. Do not upload or forward. Delete your copy after the check.</p>"
           "<h1>Second-reader check: where does the member say their coping comes from?</h1>"
           "<p>About 45 minutes. For each of the 20 stories, pick <b>one</b> answer. Work alone and do not open the results pack first. "
           "There is nothing to guess: where we disagree shows us which rule is unclear, and that is the point of the check.</p>"
           f"<div class='rules'><h3>The four answers</h3><table>{rules}</table>"
           "<p><b>Unsure between two answers? Pick the weaker one.</b> 'Credited to the community' is the strongest claim; "
           "'No source named' is the weakest. Judge only what the member says, not what you think is true. "
           "The interviewer's question is shown for context; if it suggested the programme, say so in the box.</p></div>"
           + "".join(cards)
           + "<h2>Done?</h2><p>Your name: <input id='who' placeholder='Franka or Tanja'></p>"
           "<button onclick='collect()'>Copy my answers</button> <span id='msg'></span>"
           "<textarea id='out' placeholder='Your answers appear here after you click the button'></textarea>"
           f"<script>{SHEET_JS}</script></body></html>")
    (OUT_PRIVATE / "second-reader-sheet.html").write_text(doc, encoding="utf-8")


# ---------------------------------------------------------------- results pack (private, for the team)
def md_to_html(md, svg_dir):
    """Just enough Markdown for our own generated files: headings, tables, images, lists, paragraphs."""
    import re
    def inline(s):
        s = esc(s).replace("&lt;br&gt;", "<br>")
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
        elif line.startswith(">"):
            if line.strip(">").strip():
                out.append(f"<blockquote>{inline(line.lstrip('>').strip())}</blockquote>")
        elif re.match(r"^(\d+\.|-) ", line):
            out.append(f"<p class='li'>{inline(line)}</p>")
        elif line.strip():
            para.append(line.strip())
    flush()
    return "\n".join(out)


def results_pack():
    parts = []
    for name, base in [("README.md", OUT_PUBLIC), ("table-1-sample.md", OUT_PRIVATE), ("table-2-quotes.md", OUT_PRIVATE),
                       ("appendix-theme-grid.md", OUT_PRIVATE), ("table-b-evidence.md", OUT_PRIVATE)]:
        p = base / name
        if p.exists():
            parts.append(md_to_html(p.read_text(encoding="utf-8"), OUT_PUBLIC))
    css = ("body{font-family:Helvetica,Arial,sans-serif;font-size:11pt;color:#1a1a1a;max-width:1000px;margin:24px auto;padding:0 16px}"
           "h1{font-size:18pt;margin-top:28px;border-bottom:2px solid #1a1a1a;padding-bottom:4px}h2{font-size:13.5pt;margin-top:22px}"
           "table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:8px 0 14px}th{text-align:left;border-bottom:1.5px solid #1a1a1a;padding:4px 6px}"
           "td{border-bottom:1px solid #ddd;padding:4px 6px;vertical-align:top}.fig svg{width:100%;height:auto}.li{margin:4px 0 4px 12px}"
           "blockquote{margin:4px 0 4px 12px;padding-left:10px;border-left:3px solid #ccc;font-size:10pt}"
           ".banner{background:#fdecec;border:1px solid #b03a3a;padding:8px 12px;font-weight:bold}"
           "@media print{h1{page-break-before:always}h1:first-of-type{page-break-before:avoid}tr,.fig{page-break-inside:avoid}}")
    doc = (f"<!doctype html><html><head><meta charset='utf-8'><title>Section 4 results pack</title><style>{css}</style></head><body>"
           "<p class='banner'>CONFIDENTIAL: verbatim interview quotes. For the research team and supervisor only. Do not upload or forward.</p>"
           + "\n".join(parts) + "</body></html>")
    path = OUT_PRIVATE / "results-pack.html"
    path.write_text(doc, encoding="utf-8")
    return path


def to_pdf(html_path):
    chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    if not chrome.exists():
        return
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as prof:  # throwaway profile and mock keychain, so no Keychain prompt
        subprocess.run([str(chrome), "--headless=new", "--disable-gpu", "--use-mock-keychain",
                        "--password-store=basic", "--no-first-run", f"--user-data-dir={prof}",
                        "--no-pdf-header-footer", f"--print-to-pdf={html_path.with_suffix('.pdf')}",
                        html_path.as_uri()], capture_output=True, timeout=120)


def main():
    d = load()
    c = count(d)
    OUT_PUBLIC.mkdir(parents=True, exist_ok=True)
    (OUT_PUBLIC / "figure-1-data-structure.svg").write_text(figure_1(d, c), encoding="utf-8")
    (OUT_PUBLIC / "figure-2-model.svg").write_text(figure_2(d, c), encoding="utf-8")
    (OUT_PUBLIC / "README.md").write_text(tables_md(d, c), encoding="utf-8")
    private_outputs(d, c)
    to_pdf(results_pack())

    member_turns = sum(1 for s in d["segs"].values() if s["role"] == "member")
    coded = len({r["segment_id"] for r in d["codes"]})
    print(f"{len(d['codes'])} codes on {coded} of {member_turns} member turns; {len(d['concepts'])} concepts, "
          f"{len(c['themes'])} themes; {len(d['stories'])} stories; {len(d['quotes'])} quotes")
    for tid in sorted(c["themes"]):
        t = c["themes"][tid]
        print(f"  {tid} {t['level']:<10} {len(t['members'])}/5 {''.join(sorted(t['members'])):<5} {len(t['turns']):>3} turns  {t['name']}")
    print("  table B:", {m: dict(c["table_b"][m]) for m in MEMBERS})
    print("  pairs:", {k: sorted(v["members"]) for k, v in c["pairs"].items()})
    print("  rules:", {r: "".join(sorted(ms)) for r, ms in sorted(c["rule_members"].items())})


if __name__ == "__main__":
    main()
