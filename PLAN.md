# Plan of action

Status: 2 December 2026. Transcripts converted, anonymised and independently checked (local only). Analysis method decided (`analysis/method.md`). Course rules (slide 16): paper of **18 (±2) pages of text** including main tables and figures (references and appendices extra), plus a **15-minute presentation** in which every member speaks, plus an **individual contribution form**. **All due via Moodle by 16 December, 12am; one submission per team.** We treat that as the end of 15 December.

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

These are the interfaces. Each is a file in `analysis/` (or the private coding sheet) that the other owners can use without reading the transcripts.

1. **Sample table** (for Section 3): alias, how they joined (solo or team, with or without an idea), team status at interview, prior entrepreneurship course, interview length. Kept private and in the Typst project, because together these details identify members of the batch.
2. **Codebook** (for Section 3): code names, definitions, examples paraphrased, not quoted.
3. **Data structure figure** (Section 4, Figure 1): first-order concepts, second-order themes, aggregate dimensions, in the Gioia layout.
4. **Representative quotes table** (Section 4, Table 2): two to three short quotes per second-order theme, labelled by alias. Lives in the Typst project, not in this public repo.
5. **Process model** (end of Section 4, used by Section 5): how community practices lead to what members learn about coping with uncertainty, including the downsides.
6. **Limitations list** (for Section 5): sample deviations, no organiser interview, insider role, AI transcription.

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

- **No organiser interview.** The proposal planned one organiser for the official view. Replacement: a short document analysis of public programme material (website, application page, social posts) as the "official curriculum" baseline. This must be stated in Section 3.
- **The sample differs from the proposal's criterion** ("joined solo, formed a team"). Only one member clearly fits; the others joined with a team and split, left the programme at the midterm, or are still mostly solo. Section 3 should report this honestly and use the variation as contrast rather than hide it. Per-member details stay in the private sample table.
- **Insider role.** Two transcripts mention the insider author by name (now blurred). The analysis must make sure his reading does not dominate any interview where he is personally involved.
- **Interview E** has no date or duration in the file.
- **Interview lengths** were 25 to 40 minutes, below the 45 to 60 minutes stated in the proposal.

## 5. Timeline (dates to confirm once the deadline is known)

| When | What | Who |
|---|---|---|
| By 4 Dec | Assumptions memo; public programme material saved with date (official-message check) | Abhinav |
| By 6 Dec | All five interviews coded; first-order list frozen | Abhinav |
| By 7 Dec | Quotes checked against audio | Interviewers |
| By 8 Dec | Data structure, unwritten-rules table, model drafted; team checks themes against quotes | Abhinav; Franka and Tanja check |
| By 10 Dec | Section 4 and data parts of Section 3 drafted; handed to Tanja for Discussion | Abhinav |
| By 13 Dec | Full draft; page count checked against 18 (±2) | All |
| 14 to 15 Dec | Slides (every member speaks), contribution form, final read-through, PDF | All |
| **15 Dec, 23:59** | Upload to Moodle (official: 16 Dec, 12am) | One person, tbd |
