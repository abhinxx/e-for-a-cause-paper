# How we code the interviews

**Owner:** Abhinav. **For:** Franka and Tanja, and anyone checking our work. **Status:** 2 December 2026. The pipeline is built and tested on the real transcripts; coding starts next.

**In one paragraph:** "Coding" here does not mean programming. It means reading the interviews and putting short labels on what people say, like highlighting a book and writing notes in the margin. Then we group those labels into themes and count how many of the five members said each thing. The computer only does the bookkeeping: cutting the transcripts into a spreadsheet, keeping everything in order, and counting and drawing the result. The thinking (which label, which theme, what it means) is done by a person. Specialist programs such as MAXQDA, NVivo and ATLAS.ti do the same bookkeeping with a click-and-highlight interface. We do it with a spreadsheet and two short Python scripts instead, because with five interviews and one coder that is simpler, free, and every step is visible.

---

## 1. What kind of work is this?

| Question | Answer |
|---|---|
| What is it called? | **Qualitative data analysis**, and the labelling step is **qualitative coding**. |
| Is it programming? | No. The scripts are about 200 lines in total and only move text around. |
| Is it data science? | Partly. Cleaning and structuring the data and counting the results look like data science. The core step does not: there is no statistics or model, just careful reading and judgement. |
| What does the "standard software" do? | MAXQDA, NVivo and ATLAS.ti (called CAQDAS, computer-assisted qualitative data analysis software) let you highlight a passage, attach a code, and later pull up every passage with that code. They organise the work. They do **not** produce findings by themselves. |
| Why not use one? | For five interviews it adds a licence, a learning curve and a file format the team cannot open. Our setup does the same three jobs: **store** the text, **label** it, and **retrieve and count** by label. Spreadsheets are an accepted tool for this (O'Connor & Joffe, 2020). |

```mermaid
flowchart LR
    subgraph S["Specialist software (MAXQDA, NVivo, ATLAS.ti)"]
        S1["Import transcripts"] --> S2["Highlight passage,<br/>attach code"] --> S3["Retrieve all passages<br/>per code, charts"]
    end
    subgraph O["Our setup"]
        O1["segment.py cuts transcripts<br/>into a spreadsheet"] --> O2["Type labels into<br/>spreadsheet columns"] --> O3["summarise.py groups, counts,<br/>draws the data structure"]
    end
```

## 2. The tools

| What | Tool | Where it lives | Public? |
|---|---|---|---|
| Original recordings and transcripts | Teams and Wispr exports (.docx) | Interviewers, plus a read-only copy in `private/sources/` | No |
| Cleaned transcripts | Markdown (.md), plain text anyone can open | `private/transcripts/` | No |
| Coding sheet | CSV spreadsheet, opened in Excel, Numbers or Google Sheets | `private/coding/segments.csv` | No |
| Scripts | Python 3, standard library only, nothing to install | `tools/` | Yes (they contain no data) |
| Data structure and counts | Generated Markdown with a Mermaid chart (GitHub draws it) | `analysis/output/` | Yes (labels and counts, no quotes) |
| Quote bank | Generated Markdown, all coded quotes per theme | `private/coding/quote-bank.md` | No |
| The paper | Typst | Team's Typst project | Submitted, not public |

## 3. The whole pipeline

```mermaid
flowchart TB
    A["1 Originals<br/>5 recordings and .docx transcripts"] -->|"done: anonymise, convert,<br/>fix speaker labels"| B["2 Clean transcripts<br/>5 Markdown files, Person A to E"]
    B -->|"done: tools/segment.py"| C["3 Coding sheet<br/>660 turns, 329 from members,<br/>one row each"]
    C -->|"next: Abhinav reads and labels<br/>(about 1 to 2 hours per interview)"| D["4 Coded sheet<br/>labels in 9 extra columns"]
    D -->|"tools/summarise.py"| E["5a Data structure and counts<br/>public, no quotes"]
    D -->|"tools/summarise.py"| F["5b Quote bank<br/>private, all quotes per theme"]
    E --> G["6 Team check<br/>Franka and Tanja read each theme's<br/>quotes: does the evidence hold?"]
    F --> G
    G -->|"fix labels, rerun"| D
    G --> H["7 Findings section<br/>figure, quote table, text"]
    H --> I["8 Discussion<br/>Tanja"]
```

## 4. Data cleaning: what was done and why

| Problem in the raw data | What we did | Check |
|---|---|---|
| Real names of members, organisers, coaches and friends | Replaced with Person A to E and bracketed roles ("[organiser 2]") | Independent review found no names left |
| Strong identifiers (employer, university, sport) | Generalised ("[a large automotive company]") | Same review |
| Wispr mixes up speakers | Every turn re-checked by judgement; there are always exactly two speakers | Script confirmed not a single word changed; 2 short turns marked `[speaker uncertain]` |
| Teams splits sentences across lines | `segment.py` merges consecutive pieces from the same speaker into one turn | 660 turns in total |
| Transcription errors ("e-mail" for the programme name) | Marked as unclear, not silently corrected | Every quote we use is checked against the audio (`quote_ok` column) |
| Raw files must not leak | Everything with text lives in `private/`, which git ignores | GitHub shows only scripts and documents |

The cleaned transcripts are the master copies. We never edit the originals.

## 5. The coding sheet

One row per speaking turn. The first eight columns are filled in by the script; the last nine are filled in by hand. Interviewer rows stay in the sheet for context but are not coded.

| Column | Filled by | Meaning | Example |
|---|---|---|---|
| `segment_id` | script | Interview letter plus turn number | `D-184` |
| `interview`, `line`, `time`, `speaker`, `role`, `words`, `text` | script | Where the turn is and what was said | `D`, line 377, member, 33 words |
| `episode_id` | hand | Which uncertainty story this belongs to | `D-E3` (third story in D) |
| `layer` | hand | `practice` (what happens in the programme), `learning` (what the member now does differently) or `context` (earlier life) | `learning` |
| `first_order` | hand | Short label in the member's own words | "this is possible in one week" |
| `second_order` | hand | Theme in research language | Peer benchmarking |
| `dimension` | hand | Broad group of themes | Calibrating against peers |
| `unwritten_rule` | hand | The norm, if the member describes one | "No limit on hours" |
| `official` | hand | Does the programme's public material state it? `yes`, `no` or `unclear` | `no` |
| `quote_ok` | hand | `yes` once checked against the audio | `yes` |
| `note` | hand | Doubts, alternative explanations | "Prior research career may explain this too" |

## 6. Coding one interview, step by step

```mermaid
flowchart TB
    R["Read the whole interview once,<br/>no labels; write 3 to 5 lines of memo"] --> EP["Mark the episodes:<br/>each concrete situation of uncertainty<br/>gets an episode_id"]
    EP --> T["Go turn by turn through the member's rows"]
    T --> Q{"Is this turn about coping<br/>with uncertainty?"}
    Q -->|no| T
    Q -->|yes| L1["Write a first-order label,<br/>in the member's words"]
    L1 --> L2["Set the layer:<br/>practice, learning or context"]
    L2 --> HC{"Does the member describe<br/>an unwritten rule?"}
    HC -->|yes| HR["Fill unwritten_rule;<br/>check the public programme material;<br/>set official"]
    HC -->|no| N
    HR --> N["Note doubts or<br/>alternative explanations"]
    N --> T
    T -->|"end of interview"| LOG["Decision log: labels merged,<br/>renamed or dropped, and why"]
```

After all five interviews, group the first-order labels into themes and the themes into two to four dimensions (filling `second_order` and `dimension`), then run `summarise.py`. Expect many labels at first and merge them down to roughly 25 to 30 (Gioia et al., 2013).

## 7. Worked examples: from transcript to finding

These three examples come from the real transcripts and show the path from one passage to each result level. Quotes are short and anonymised, as they would appear in the paper. The labels are a first suggestion; the real coding may change them.

### Example 1, primary level: peers show what is possible

| Step | Content |
|---|---|
| Transcript (Person D, turns `D-182` and `D-184`) | Seeing "what they did in one week" when other members present: "on the one hand, wow, you don't want to fall behind, but … this is possible, like, in one week." |
| Episode | `D-E3`: watching other teams present weekly progress |
| Layer | The presentations are a `practice`; the changed sense of pace is a `learning` |
| First-order label | "this is possible in one week" |
| Theme | Peer benchmarking |
| Dimension | Calibrating against peers |
| Other members | Person C makes the same point about other teams sending thousands of outreach emails: in the programme "you get inspired" and learn "what is possible". A first read finds the idea in 4 of 5 interviews; coding must confirm it. |
| Level | **Primary**: shared by at least 4 members, with a practice linked to a learning in the same story |
| Sentence in Findings | "Members described the weekly progress of their peers as a benchmark that reset what they thought was achievable in a week." |

### Example 2, secondary level: an unwritten rule about effort

| Step | Content |
|---|---|
| Transcript (Person E) | "if you want to make it, then you have to work hard, and there's no way around it" and nobody is "looking on the clock", but "you have to … keep yourself accountable" |
| Layer | `learning` (holding himself accountable), plus the norm behind it |
| `unwritten_rule` | No limit on hours; effort shows at the midterm |
| Official check | Search the programme's public pages for time expectations. If none are stated, `official = no` |
| Other members | Several members mention time pressure on a first read. Coding must confirm how many describe the norm itself; if fewer than 2, it drops to tertiary. |
| Level | **Secondary**: a norm described by at least 2 members and not stated officially, so it counts as hidden curriculum. Its cost (strain, overwork) is reported with it. |

### Example 3, tertiary level: selection as signalling

| Step | Content |
|---|---|
| Transcript (Person B) | Selection rewards knowing the right buzzwords and appearances: "and know your competitors. That's it. And … wear the jacket. That's it." |
| Theme | Selection as signalling |
| Other members | Only Person B, who left at the midterm; others describe selection as fair |
| Level | **Tertiary**: one member, contested by others. Reported briefly as a contrasting view and a question for future research, not as a finding |

### Example 4, how a learning link is built inside one story

| Step | Content |
|---|---|
| Transcript (Person C) | A coach advised her to work through a standard list of co-founder questions; another pair spent "six hours" on three questions while she and her co-founder took one hour. Afterwards: "maybe we didn't take this seriously." |
| Episode | `C-E2`: testing fit with a co-founder |
| Practice | Coach advice plus seeing how another pair did it |
| Learning | Check team fit early and seriously |
| Why it matters | Practice and learning sit in the same story and the member makes the link herself. That is the evidence the proposal promised ("link them only where a story shows one led to the other"). |

## 8. Data management rules

1. **Originals are read-only.** They stay in `private/sources/` and are never edited.
2. **Clean transcripts are the master copies.** Any correction (for example after an audio check) is made there and noted in the decision log.
3. **One coding sheet.** `private/coding/segments.csv` is the only place labels are written. `segment.py` refuses to overwrite it once coding has started.
4. **Public or private by content.** Anything with verbatim text stays private. Labels, counts, scripts and method documents go on GitHub.
5. **Regenerate, don't hand-edit outputs.** The data structure and quote bank are always produced by `summarise.py` from the sheet, so the figure in the paper always matches the coding.
6. **Decision log.** Every merge, rename or drop of a label gets one line: date, what changed, why. This is the audit trail for Section 3.

## 9. How to run it

```bash
python3 tools/segment.py      # once: transcripts -> private/coding/segments.csv
# ... code in the spreadsheet ...
python3 tools/summarise.py    # any time: sheet -> analysis/output/ and quote bank
```

## 10. Next steps

| When | What | Who |
|---|---|---|
| 3 to 4 Dec | Assumptions memo; save the programme's public pages with the date | Abhinav |
| 4 to 6 Dec | Code all five interviews in the sheet; decision log | Abhinav |
| 6 Dec | Group labels into themes and dimensions; run `summarise.py` | Abhinav |
| 7 Dec | Check every planned quote against the audio | Interviewers |
| 8 Dec | Team check: does each theme's evidence hold? | Franka and Tanja |
| 10 Dec | Findings section and data part of Method drafted | Abhinav |

## References

- Gioia, D. A., Corley, K. G., & Hamilton, A. L. (2013). Seeking qualitative rigor in inductive research. *Organizational Research Methods, 16*(1), 15-31. https://doi.org/10.1177/1094428112452151
- O'Connor, C., & Joffe, H. (2020). Intercoder reliability in qualitative research. *International Journal of Qualitative Methods, 19*, 1-13. https://doi.org/10.1177/1609406919899220
