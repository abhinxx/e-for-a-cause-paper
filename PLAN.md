# Plan of action

Status: 8 December 2026. **All five interviews coded; second version of figures and tables ready for the paper** (see [`analysis/findings.md`](analysis/findings.md)). **Next: the four team checks in [`TEAM-GUIDE.md`](TEAM-GUIDE.md).** Course rules (slide 16): paper of **18 (±2) pages of text** including main tables and figures (references and appendices extra), plus a **15-minute presentation** in which every member speaks, plus an **individual contribution form**. **All due via Moodle by 16 December, 12am; one submission per team.** We treat that as the end of 15 December.

## 1. Paper structure and owners

| Section | Content | Owner | Needs from others |
|---|---|---|---|
| 1 Introduction | Problem, motivation, RQ (adapted from proposal 1 and 3) | Franka | One-paragraph summary of results (from 4) |
| 2 Theoretical background | EE and uncertainty, student clubs, hidden curriculum (proposal 2) | Franka | Nothing; can start now |
| 3 Method: research design and case | Why a single case, the programme as a type, uncertainty definition | Franka | Nothing |
| 3 Method: data collection and analysis | Sample, interviews, coding steps, insider role, checks | Abhinav | Nothing |
| **4 Results** | **Data structure, quote table, results per dimension, unwritten rules, model** | **Abhinav** | Section 2 concepts to name themes against |
| 5 Discussion | Meaning of results against the literature, the three contributions, limitations | Tanja | Results at three levels, model, surprises, limitations (from 4) |
| 6 Conclusion | Answer to the RQ, future research | Tanja | Everything |

Rule of thumb: anything that touches the interview data is Abhinav's; literature and framing are Franka's; meaning and conclusions are Tanja's. Proposal split for reference: Abhinav wrote proposal Sections 3 (Research Question) and 4 (Qualitative Design).

**Page budget (18 pages of text, figures and tables included):** Introduction 1.5 · Theory 3.5 · Method 2.5 · Findings 6 · Discussion 3.5 · Conclusion 1.

What comes out of the data and how strong each claim can be: [`analysis/results-map.md`](analysis/results-map.md).

The paper text lives in the team's Typst project. This repository holds the analysis that feeds it.

## 2. What Section 4 hands to the other sections

These are the interfaces. Each is a file the other owners can use without reading the transcripts. **Status 8 Dec: items 1 to 6 exist in a second version; the checks in TEAM-GUIDE are still open.** The private ones are in `private/output/` and collected in `results-pack.pdf`, which Abhinav shares with the team directly (never via GitHub).

1. **Sample table** (for Section 3): done, `private/output/table-1-sample.md`. Kept private and in the Typst project, because together these details identify members of the batch.
2. **Codebook** (for Section 3): done, [`analysis/codebook.csv`](analysis/codebook.csv).
3. **Data structure figure** (Section 4, Figure 1): done, [`analysis/output/figure-1-data-structure.svg`](analysis/output/figure-1-data-structure.svg).
4. **Representative quotes table** (Section 4, Table 2): done, two quotes per theme, `private/output/table-2-quotes.md`. Audio check pending (`private/output/audio-check.md`).
5. **Process model** (end of Section 4, used by Section 5): done, [`analysis/output/figure-2-model.svg`](analysis/output/figure-2-model.svg), with propositions P1 to P4 in `findings.md`.
6. **Limitations list** (for Section 5): done, section 6 of `findings.md`.
7. **Paper tables 3 to 5** (Section 4): done, Tables B, C, D in [`analysis/output/README.md`](analysis/output/README.md). Table 5 needs Tanja's official-material column.

## 3. Section 4 analysis method

Decided: Gioia methodology as in the proposal, applied without template claims (no saturation, no agreement score, model labelled tentative). Full steps, coding sheet columns, figure and table formats, and trustworthiness checks are in [`analysis/method.md`](analysis/method.md).

Full texts to download through the library (for exact page numbers; save to `private/sources/literature/`, not the repo):

1. Gioia, Corley & Hamilton (2013), ORM 16(1): the method we cite most. **Have it** (with Eisenhardt 1989, Langley & Abdallah 2011, Gibbert & Ruigrok 2010 and others from the team folder).
2. Gioia et al. (2022), JMI 31(3), "A curated debate" on templates.
3. Pratt, Sonenshein & Feldman (2022), ORM 25(2), "Moving beyond templates".
4. Pratt (2009), AMJ 52(5), "For the lack of a boilerplate" (power and proof quotes).
5. O'Connor & Joffe (2020), IJQM 19 (double coding without a score). Open access.
6. Magnani & Gioia (2023), IBR 32(2) (Gioia in entrepreneurship research).
7. Gehman et al. (2018), JMI 27(3) (Gioia vs Eisenhardt vs Langley), optional.

## 4. Issues found in the data that the paper must handle

- **No organiser interview.** The proposal planned one organiser for the official view. Replacement: compare the unwritten rules (Table D in `analysis/output/README.md`) with the public E-Lab material. **Owner: Tanja, as part of the Discussion.** This must be stated in Section 3.
- **The sample differs from the proposal's criterion** ("joined solo, formed a team"). Only one member clearly fits; the others joined with a team and split, left the programme at the midterm, or are still mostly solo. Section 3 should report this honestly and use the variation as contrast rather than hide it. Per-member details stay in the private sample table.
- **Insider role.** Two transcripts mention the insider author by name (now blurred). The analysis must make sure his reading does not dominate any interview where he is personally involved.
- **Interview E** has no date or duration in the file.
- **Interviewers of C, D and E** are not recorded in the files. Section 3 states that the insider author conducted no interview; this must be confirmed.
- **Interview lengths** were 25 to 40 minutes, below the 45 to 60 minutes stated in the proposal.

## 5. Timeline

| When | What | Who |
|---|---|---|
| Done 7 Dec | All five interviews coded; data structure, unwritten rules, model, quote table, results pack | Abhinav |
| Done 8 Dec | Second version: Table B on stories with rules, themes trimmed, paper-ready tables, team guide | Abhinav |
| By 9 Dec | Blind second-reader check of 20 stories (TEAM-GUIDE task 2) | Franka |
| By 9 Dec | Quotes used in the paper checked against the audio; date and length of interview E | Interviewers |
| By 9 Dec | Team check: each theme against its quotes in the results pack | Franka and Tanja |
| By 10 Dec | Section 4 and data parts of Section 3 written; handed to Tanja for Discussion | Abhinav |
| By 11 Dec | Official-material comparison of the unwritten rules; Discussion drafted | Tanja |
| By 13 Dec | Full draft; page count checked against 18 (±2) | All |
| 14 to 15 Dec | Slides (every member speaks), contribution form, final read-through, PDF | All |
| **15 Dec, 23:59** | Upload to Moodle (official: 16 Dec, 12am) | One person, tbd |
