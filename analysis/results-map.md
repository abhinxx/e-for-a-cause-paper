# From data to results: what we do with the five interviews

**Owner:** Abhinav (Section 4, Results). **For:** the whole team. **Status:** 2 December 2026, plan plus candidate findings from a first full read of all five transcripts. Nothing is coded yet, so every finding below is a hypothesis that coding must confirm or drop.

**In one paragraph:** we turn about 16,000 words of member talk into three levels of results. The **primary** result answers the research question: through which community practices members learn to cope with uncertainty. The **secondary** result is the hidden curriculum: the unwritten rules behind that learning, and what they cost. The **tertiary** results are contrasts and open questions that we only report as ideas for future research. The rule for each level is how much evidence it needs, so that we can still reach a clear conclusion with only five interviews.

How the coding is actually done (tools, scripts, data cleaning, worked examples from transcript to finding) is in [`how-we-code.md`](how-we-code.md). The methodological reasoning is in [`method.md`](method.md). This file explains what comes out of the analysis and how strong each claim can be.

---

## 1. The pipeline: from transcripts to results

```mermaid
flowchart LR
    D["5 interviews<br/>about 16,000 words<br/>from members"] --> E["Episodes<br/>one concrete situation<br/>of uncertainty each"]
    E --> T{"Tag every<br/>coded passage"}
    T --> P["Practice<br/>what happens in<br/>the programme"]
    T --> L["Learning<br/>what members now<br/>do differently"]
    T --> X["Context<br/>earlier experience,<br/>life situation"]
    T --> H["Unwritten rule<br/>a norm members<br/>describe"]
    H --> O["Check against public<br/>programme material"]
    P --> F1["1st-order concepts<br/>members' own words"]
    L --> F1
    X --> F1
    F1 --> F2["2nd-order themes<br/>research language"]
    F2 --> AG["Aggregate dimensions<br/>2 to 4"]
    AG --> R1["PRIMARY<br/>how members learn<br/>to cope"]
    O --> R2["SECONDARY<br/>hidden curriculum<br/>and its costs"]
    AG --> R2
    F2 --> R3["TERTIARY<br/>contrasts and<br/>open questions"]
```

## 2. Three levels of results and the evidence each needs

```mermaid
flowchart TB
    R1["PRIMARY: answer to the research question<br/>Which community practices teach members to cope with uncertainty"]
    R2["SECONDARY: the hidden curriculum<br/>Which unwritten rules carry that learning, and what they cost"]
    R3["TERTIARY: contrasts and open questions<br/>What only one member shows, or what members disagree on"]
    R1 --> S4["Section 4.1 to 4.3<br/>Figure 1 data structure<br/>Figure 2 model"]
    R2 --> S44["Section 4.4<br/>Table 3 unwritten rules"]
    R3 --> S5["Short Section 4.5<br/>then Discussion and<br/>future research"]
```

| Level | Claim we make | Evidence rule | Example from our data | Goes into |
|---|---|---|---|---|
| **Primary** | "Members learn to cope with uncertainty through X" | Theme raised by **at least 4 of 5** members, with **at least two concrete episodes** where a practice led to a change | Peers' weekly progress resets what members think is possible (Persons C and D, about 4 of 5 on a first read) | Section 4.1 to 4.3, Figures 1 and 2; the core of the conclusion |
| **Secondary** | "An unwritten rule in the community is X, and it costs Y" | Norm described by **at least 2** members **and** not found in the public programme material collected on a stated date | "You have to work hard, and there's no way around it" (Person E): no limit on hours, effort shows at the midterm | Section 4.4, Table 3; feeds the hidden-curriculum contribution |
| **Tertiary** | "One case suggests X; future research should check" | One member only, or members contradict each other | Selection rewards buzzwords and appearances (Person B only) | One short subsection, then Discussion and limitations |

Counting members ("4 of 5") only tells us how widely a theme is shared. It is not a statistic and the paper should say so.

## 3. Candidate findings from the first read

These come from reading all five transcripts once, plus a rough keyword check. They are a starting map for coding, not results.

**How members describe uncertainty.** For most members the hardest unknown is **who to build with**: finding, testing and leaving co-founders comes up in 4 of 5 interviews. After that come what to build and how to approach the market. Most call uncertainty more a chance than a risk.

**Candidate aggregate dimensions (primary):**

| Candidate dimension | What happens (practice) | What members say they learned | Support (first read) |
|---|---|---|---|
| **Calibrating against peers** | Peers present weekly progress and members watch how others work; a reference group to share problems with | What seems possible gets reset ("I didn't know that was possible") and the pace goes up; they share doubts selectively, openly with friends and less with competitors | 4 to 5 of 5 |
| **Normalising trial and error** | Trying out co-founders and splitting is accepted; pivots are expected; work in small hypothesis-and-test steps | Act and iterate instead of overthinking; check team fit early and explicitly; stand by a decision without being certain | 4 of 5 |
| **Performing under selection** | Open-ended time expectations; the midterm pitch removes about half the teams; progress has to be visible | Hold yourself accountable; make your work visible; learn what the jury wants to hear | 4 of 5, contested by 1 |

**Context, the main alternative explanation.** All five members name earlier life experience as their main source of coping: earlier start-ups, moving countries, research, competitive sport, finance jobs. Only one had a short entrepreneurship course. A realistic primary conclusion is therefore that **the programme shapes how and how fast members cope, more than whether they can**. We must report this and not hide it.

**Candidate unwritten rules (secondary):**

| Unwritten rule as members describe it | Members | Stated officially? |
|---|---|---|
| There is no limit on hours, and a lack of effort shows at the midterm | 3, contested by 1 | to check |
| Testing and leaving a co-founder is normal, not failure | 3 | to check |
| Show your progress, or it does not count | 2 to 3 | to check |
| Ask specific questions; share doubts with friends, less with competitors | 2 | to check |
| Pivoting is part of the process | 3 | probably official (a workshop covered sunk costs), so it is **not** hidden curriculum. A useful worked example of the check |

**Costs to report (secondary):** a week of burnout after a team split, strain from doing the programme alongside a full-time job, fear of criticism while work is unfinished, guarded openness because of competition, and one member's view that selection rewards prestige signals and buzzwords more than the product.

**Tertiary candidates:** the critical member's account of selection as signalling and gatekeeping; one remark on women founders doubting themselves more; whether joining solo or with a team changes the learning (we have only one or two cases of each, so we cannot compare).

### Candidate model (Figure 2, tentative)

```mermaid
flowchart LR
    U["Uncertainty<br/>who to build with<br/>what to build<br/>whether to continue"] --> PR["Community practices<br/>peers' visible progress<br/>peer talk<br/>co-founder testing<br/>midterm selection"]
    PR --> LC["Learned ways of coping<br/>act and iterate<br/>share doubts selectively<br/>check team fit early<br/>make work visible"]
    PR -. "costs" .-> CO["Downsides<br/>overwork<br/>guarded openness<br/>performing for the jury"]
    PE["Earlier experience<br/>start-ups, research,<br/>sport, finance"] -. "shapes" .-> LC
    HC["Hidden curriculum<br/>unwritten rules"] -. "carries" .-> PR
```

The model shows links that members themselves describe. It does not claim cause and effect.

## 4. What is realistic with five interviews

| We can do | We should not try |
|---|---|
| One data structure with 2 to 4 dimensions | Claim saturation or completeness |
| A quote table with 2 to 3 quotes per theme, spread across members | Compare subgroups (solo vs team, by gender, by background); one or two cases each |
| Compare unwritten rules with the public programme material | Describe the organisers' intended curriculum; we have no organiser interview |
| A simple tentative model with the downsides shown | Claim cause and effect, or change over time (one interview each, about a month into the programme) |
| Keep the critical member as a contrasting case | Generalise to all student clubs or incubators |
| Say how many members raise each theme | Percentages or statistics |

## 5. How this connects to the other sections

```mermaid
flowchart LR
    F["Franka<br/>1 Introduction<br/>2 Theory<br/>3 Design and case"] -- "concepts to name themes" --> A["Abhinav<br/>3 Data and analysis<br/>4 Results"]
    A -- "one-paragraph summary<br/>of results" --> F
    A -- "primary, secondary, tertiary results,<br/>model, surprises, limitations" --> T["Tanja<br/>5 Discussion<br/>6 Conclusion"]
    T -- "which contributions she argues,<br/>so results cover them" --> A
```

**Boundary between Results and Discussion.** Section 4 reports what members said and how the themes connect, with quotes. It names concepts but does not argue with the literature. Section 5 says what the results mean against the literature (Pittaway et al., 2015; Farny et al., 2016; Borges et al., 2017; Frederiksen, 2025) and states the contributions planned in the proposal.

**What each person can start now:**
- **Franka:** Introduction, Theory, and the research design and case part of Method, from the proposal.
- **Tanja:** the Discussion skeleton around the three contributions in the proposal (student clubs, hidden curriculum, uncertainty), and the Conclusion outline.
- **Abhinav:** assumptions memo, public programme material, then coding of all five interviews, then Section 4 and the data part of Section 3.
- **Franka and Tanja together:** check each theme against its quotes once the data structure exists (about 8 December).
