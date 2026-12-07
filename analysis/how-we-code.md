# How we coded the interviews

**Owner:** Abhinav. **For:** Franka and Tanja, and anyone checking our work. **Status:** 7 December 2026. All five interviews are coded; results are in [`findings.md`](findings.md) (in words) and [`output/README.md`](output/README.md) (figures and tables).

**In one paragraph:** "Coding" here does not mean programming. It means reading the interviews and putting short labels on what people say, like highlighting a book and writing notes in the margin. Then the labels are grouped into themes, and we count how many of the five members said each thing. The computer only does the bookkeeping: cutting the transcripts into a spreadsheet, keeping every label next to the exact sentence it belongs to, counting, and drawing the figures. Specialist programs such as MAXQDA, NVivo and ATLAS.ti do the same bookkeeping with a click-and-highlight interface. We use spreadsheets and two short Python scripts instead, because with five interviews and one coder that is simpler, free, and every step is visible.

---

## 1. What kind of work is this?

| Question | Answer |
|---|---|
| What is it called? | **Qualitative data analysis**; the labelling step is **qualitative coding**. |
| Is it programming? | No. The scripts only move text around, count and draw. |
| Is it statistics? | No. Counts show whether something is one person's view or shared by several; with five interviews they are not statistics. |
| Why not MAXQDA or NVivo? | For five interviews they add a licence, a learning curve and a file format the team cannot open. Our setup does the same three jobs: **store** the text, **label** it, and **retrieve and count** by label. Spreadsheets are an accepted tool for this (O'Connor & Joffe, 2020). |

## 2. The pipeline

```mermaid
flowchart TB
    A["1 Originals<br/>5 recordings and transcripts"] -->|"anonymise, convert,<br/>fix speaker labels"| B["2 Clean transcripts<br/>Person A to E"]
    B -->|"tools/segment.py"| C["3 Turn sheet<br/>660 turns, 329 from members"]
    C -->|"read and label every member turn"| D["4 Codes<br/>259 labels on 216 turns"]
    K["Codebook<br/>37 concepts, 22 themes, 5 dimensions"] --> D
    D -->|"tools/analyse.py"| E["5a Figures and tables<br/>public, no quotes"]
    D -->|"tools/analyse.py"| F["5b Quote bank, quote table,<br/>results pack<br/>private"]
    E --> G["6 Team check:<br/>does each theme's evidence hold?"]
    F --> G
    G -->|"change a label, rerun"| D
    G --> H["7 Section 4<br/>and Tanja's Discussion"]
```

## 3. The files

| What | File | Public? |
|---|---|---|
| Clean transcripts (Markdown) | `private/transcripts/` | No |
| Turn sheet: one row per speaking turn | `private/coding/segments.csv` | No |
| **Codebook**: every label with its definition, theme and dimension | [`analysis/codebook.csv`](codebook.csv) | Yes |
| Unwritten rules members describe | [`analysis/rules.csv`](rules.csv) | Yes |
| **Codes**: one row per label given to a member turn | `private/coding/codes.csv` | No |
| Links: where a member says a practice changed how they cope | `private/coding/links.csv` | No |
| Quotes picked for the paper | `private/coding/quotes.csv` | No |
| Figures and tables (labels and counts) | [`analysis/output/`](output/) | Yes |
| Quote bank, quote table, evidence matrix, sample table, results pack (PDF) | `private/output/` | No |

Spreadsheets open in Excel, Numbers or Google Sheets. One answer can carry several labels, so the codes file has one row per label, not per answer.

## 4. What each column in the codes file means

| Column | Meaning | Example |
|---|---|---|
| `segment_id` | Which answer: interview letter plus turn number | `D-184` |
| `concept` | The label, a key from the codebook | `L_possible` ("Now I know what is possible") |
| `layer` | What kind of statement: `uncertainty`, `practice` (what happens in the programme), `learning` (what the member now does differently), `cost`, or `context` (earlier life) | `learning` |
| `episode` | Which concrete story of uncertainty it belongs to | `D-E4` (fourth story in D) |
| `rule` | The unwritten rule described, if any (from `rules.csv`) | `R3` |
| `source` | For learning only: what the member says caused the change (`community`, `mixed`, `own`, `earlier`) | `community` |
| `note` | Short paraphrase, doubts | "this is possible in one week" |

## 5. How the coding was done

```mermaid
flowchart TB
    R["Read the whole interview once"] --> EP["Mark the episodes:<br/>each concrete situation of uncertainty"]
    EP --> T["Go through every member answer"]
    T --> Q{"About uncertainty, the programme,<br/>coping or earlier life?"}
    Q -->|"no: greetings, product details"| T
    Q -->|yes| L1["Give it a label close<br/>to the member's words"]
    L1 --> L2["Set the layer; for a learning,<br/>record what the member says caused it"]
    L2 --> HC{"An unwritten rule?"}
    HC -->|yes| HR["Record the rule"]
    HC -->|no| T
    HR --> T
    T -->|"all five done"| G["Group labels into themes<br/>and themes into dimensions"]
```

**Rules we applied:**
1. **A learning counts as community-related only if the member makes the link** in the same story ("seeing that made me…"). We do not infer links the member did not draw.
2. **Members, not mentions.** A theme's weight is how many of the five members raise it. Interview D is the longest, so counting mentions would overweight D.
3. **Levels.** Raised by at least 4 of 5 members: main finding. 2 or 3 members: supporting finding. 1 member: contrast, reported but not generalised.
4. **Quotes are verbatim.** The script refuses any quote that is not word for word in the transcript; "..." marks a cut.
5. **Quote with care.** Each transcript lists details that identify the person when combined. Quotes and tables avoid those combinations.

## 6. Worked example: from one answer to a finding

| Step | Content |
|---|---|
| Answer (Person D, `D-184`) | Seeing what other teams did in one week: on the one hand you don't want to fall behind; on the other, "this is possible, like, in one week." |
| Episode | `D-E4`: watching other teams present their weekly progress |
| Labels | `P_peer_progress` (practice), `L_possible` (learning, caused by the community), `C_fall_behind` (cost) |
| Theme and dimension | "Seeing what is possible" in *Learning from the community*; "Acting boldly and iterating" in *Changed ways of coping* |
| Other members | Person C describes the same with other teams' outreach volume; 4 of 5 members raise the theme |
| Level | **Main finding**, with member-drawn links from 2 members |
| In the paper | 4.2, plus proposition P1 |

## 7. Data management rules

1. **Originals are read-only** (`private/sources/`).
2. **Clean transcripts are the master copies.** Corrections after the audio check go there.
3. **Public or private by content.** Anything with verbatim text stays in `private/`, which git ignores. Labels, counts, scripts and method documents go on GitHub.
4. **Regenerate, don't hand-edit outputs.** Figures and tables always come from `analyse.py`, so the paper always matches the coding.
5. **Backups.** `tools/backup.sh` keeps a version history of `private/` on this computer (never online) and a dated zip of the whole project in `~/Backups/e-for-a-cause-paper/`.

## 8. How to run it

```bash
python3 tools/segment.py     # once: transcripts -> private/coding/segments.csv
python3 tools/analyse.py     # any time: codes -> figures, tables, quote bank, results pack
bash tools/backup.sh "what changed"
```

## References

- Gioia, D. A., Corley, K. G., & Hamilton, A. L. (2013). Seeking qualitative rigor in inductive research. *Organizational Research Methods, 16*(1), 15-31. https://doi.org/10.1177/1094428112452151
- O'Connor, C., & Joffe, H. (2020). Intercoder reliability in qualitative research. *International Journal of Qualitative Methods, 19*, 1-13. https://doi.org/10.1177/1609406919899220
