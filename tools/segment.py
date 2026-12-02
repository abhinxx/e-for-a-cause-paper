"""Step 2 of the pipeline: cut the five transcripts into a coding sheet.

Reads   private/transcripts/interview-A.md ... interview-E.md
Writes  private/coding/segments.csv  (one row per speaking turn)

Each row is one turn: who spoke, where it is in the transcript, the text, and
empty columns that Abhinav fills in while coding. Consecutive pieces from the
same speaker are merged into one turn (Teams splits sentences across lines).

The CSV opens in Excel, Numbers or Google Sheets. It contains verbatim text, so
it lives in private/ and is never committed.

Usage:  python3 tools/segment.py            (refuses to overwrite a coded sheet)
        python3 tools/segment.py --force    (overwrite anyway)
Standard library only; no installs needed.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "private" / "transcripts"
OUT = ROOT / "private" / "coding" / "segments.csv"

# Columns filled in by hand during coding (see analysis/how-we-code.md)
CODING_COLUMNS = [
    "episode_id",     # e.g. D-E2: second uncertainty episode in interview D
    "layer",          # practice | learning | context
    "first_order",    # label in the member's own words
    "second_order",   # theme in research language
    "dimension",      # aggregate dimension
    "unwritten_rule", # the norm, if the member describes one
    "official",       # yes | no | unclear, after checking public material
    "quote_ok",       # yes once checked against the audio
    "note",
]
COLUMNS = ["segment_id", "interview", "line", "time", "speaker", "role",
           "words", "text"] + CODING_COLUMNS

# Two transcript formats: "**A** (3:37): text" (Teams) and "**C:** text" (Wispr)
TURN = re.compile(r"^\*\*([A-Z])(?::\*\*|\*\*)\s*(?:\(([\d:]+)\))?:?\s*(.*)$")


def turns(path):
    body_started = False
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() == "---":
            body_started = True
            continue
        if not body_started or not line.startswith("**"):
            continue
        m = TURN.match(line)
        if m:
            yield n, m.group(1), m.group(2) or "", m.group(3).strip()


def main():
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT} already exists and may contain coding. Use --force to overwrite.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for path in sorted(SRC.glob("interview-*.md")):
        key = path.stem[-1]
        merged = []
        for n, spk, ts, text in turns(path):
            if merged and merged[-1]["speaker"] == spk:
                merged[-1]["text"] += " " + text
            else:
                merged.append({"line": n, "time": ts, "speaker": spk, "text": text})
        for i, t in enumerate(merged, 1):
            rows.append({
                "segment_id": f"{key}-{i:03d}",
                "interview": key,
                "line": t["line"],
                "time": t["time"],
                "speaker": t["speaker"],
                "role": "interviewer" if t["speaker"] == "I" else "member",
                "words": len(t["text"].split()),
                "text": t["text"],
                **{c: "" for c in CODING_COLUMNS},
            })
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    members = [r for r in rows if r["role"] == "member"]
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(rows)} turns, {len(members)} member turns")
    for key in "ABCDE":
        m = [r for r in members if r["interview"] == key]
        print(f"  {key}: {len(m)} member turns, {sum(r['words'] for r in m)} words")


if __name__ == "__main__":
    main()
