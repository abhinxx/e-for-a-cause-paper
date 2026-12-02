# Learning to Cope with Uncertainty in Student-Led Tech Communities

Seminar paper for the **Advanced Seminar Entrepreneurship for a Cause**, TUM School of Management, winter term 2026/27 (Group 7, Topic 7). Supervisors: Prof. Dr. Anne Tryba and David Nawrath.

**Research question:** How do members of student-led tech communities learn to cope with entrepreneurial uncertainty?

- **Design:** exploratory single-case study (Eisenhardt, 1989) of the E-Lab, the AI start-up incubator of the student initiative TUM.ai. The case is an example of this type of programme.
- **Lens:** the hidden curriculum (Farny et al., 2016; Borges et al., 2017): what members learn from unwritten rules, beyond what the programme officially teaches.
- **Uncertainty:** doubt that blocks or delays action (McMullen & Shepherd, 2006). This is different from technical problems that have a known solution (Townsend et al., 2018).
- **Data:** five semi-structured interviews with members of one batch (November 2026), analysed inductively following Gioia et al. (2013).

## What is in this repository

| Path | What it is for |
|---|---|
| `PLAN.md` | Working plan: paper structure, who writes what, the analysis steps for Section 4, timeline and open decisions |
| `materials/interview-guide.md` | The interview guide used for all five interviews |
| `analysis/how-we-code.md` | **Start here.** How we actually code the interviews: tools, pipeline, data cleaning, the coding sheet, worked examples from transcript to finding |
| `tools/` | Two Python scripts: `segment.py` (transcripts to coding sheet) and `summarise.py` (coded sheet to data structure and counts). They contain no data |
| `analysis/results-map.md` | The three levels of results and the evidence each needs, candidate findings, and who needs what from whom |
| `analysis/method.md` | How we code the interviews and build Section 4 (Results): steps, figure and table formats, checks |

## Data protection

Interview transcripts are **not** in this repository, not even in anonymised form. Participants were told that recordings and transcripts are kept confidential and shared only with the supervisor. Transcripts, the alias key, source documents and any coding sheet that contains verbatim quotes stay in a local `private/` folder that git ignores. Quotes appear in the paper under aliases (Person A to E); this repository shows only a few short, anonymised example quotes to explain the method.

## Disclosure

One author was a member of the studied batch. He did not conduct any interviews, and the paper's method section explains how the team handled this insider role.
