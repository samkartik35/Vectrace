# VecTrace A/B Testing Design

## Variants

| Variant | Name | Features |
|---|---|---|
| **A (Control)** | Standard Diagnostic | Basic quiz + mastery tracking. Traditional red/green feedback. Weakness list. No recovery mode, reflection prompts, or emotional messaging. |
| **B (Treatment)** | Emotional VecTrace | Full emotional design: growth colours (blue/yellow/green), recovery mode, reflection prompts, momentum indicator, "you're not alone" messaging, comeback rewards, micro-wins, voice tutor encouragement. |

## Iteration Plan

| Iteration | Focus | Variable Changed |
|---|---|---|
| **1** | Recovery Mode | B adds concept recovery mode (simpler questions after 3 wrong). A keeps standard flow with no adaptation. |
| **2** | Colour System | B uses blue/yellow/green growth colours everywhere. A uses traditional red = bad, green = good. |
| **3** | Reflection Prompts | B shows "What part felt confusing?" after every wrong answer. A shows only "Incorrect" with the correct answer. |
| **4** | Full Stack | B includes all emotional features (recovery + colours + reflections + momentum + micro-wins + comeback). A is pure diagnostic only. |

## Metrics & Judging Criteria

| Metric | How Measured | Success = B Outperforms A By |
|---|---|---|
| **Concept Diagnosis Accuracy** | System's predicted weak concepts vs post-test performance | ≥ 80% identification accuracy |
| **Session Duration** | Time per session (longer = more engaged) | ≥ 20% longer |
| **Retry Rate** | % students who retry after failure | ≥ 30% higher |
| **Mastery Convergence Speed** | Questions needed to reach 0.65 mastery | ≥ 15% faster |
| **Session Completion Rate** | % users completing full quiz session | ≥ 25% higher |
| **User Satisfaction (NPS)** | Post-session 1-5 rating | Mean ≥ 4.0 |
| **Recovery Rate** | % recovering after 3+ wrong (answering correctly next) | ≥ 40% higher |

## Statistical Approach

- **Sample**: 3–5 students per variant (prototype-scale)
- **Method**: Paired comparison, Cohen's d effect size
- **Duration**: 2 sessions per student (1 week apart)
- **Assignment**: Random on first visit (`ab_variant` field in MasteryProfile)

## Implementation

The `ab_variant` field is set in `MasteryProfile` on first `/initialize` call. The frontend reads `profile.ab_variant` and conditionally renders:
- **Variant A**: Hides recovery screen, reflection prompt, momentum bar, comeback banner. Uses red/green.
- **Variant B**: Shows all emotional design components. Uses blue/yellow/green only.

Metrics are collected server-side per student and can be exported for analysis.
