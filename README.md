# QuickBite: Why Users Churn and What to Build Next

> **A product & business-analysis case study:** funnel analysis, churn-driver modelling, review mining, RICE prioritisation, user stories and an A/B test plan for a food-delivery app.

![Churn drivers](charts/04_churn_drivers.png)

## Business problem

QuickBite (fictional food-delivery app, 12,000 users acquired Jan-Jun 2025) is spending heavily on acquisition, but only **13.8% of sessions end in a paid order** and **monthly retention falls from 79% (M1) to 54% (M5)**. The product team asks:

1. Where in the funnel are we losing people?
2. What experiences make new users churn?
3. What should we build first, and how will we know it worked?

## TL;DR: findings

| # | Insight | Evidence |
|---|---------|----------|
| 1 | **Checkout is the leakiest high-intent step.** 40.3% of users who reach checkout don't pay | 20,796 reach checkout, 12,422 pay |
| 2 | **Fees drive that abandonment.** Checkout conversion falls from **73.7% (free delivery) to 52.6% (₹49-59 fee)**; ETA >50 min converts 53.4% vs 61% at ≤40 min | `charts/02` |
| 3 | **But fees do *not* drive churn.** First-order fee ≥ ₹49 has odds ratio 1.07 (CI 0.94-1.20, not significant). Same for promos | `charts/04` |
| 4 | **Service failures do.** Cancelled first order: OR **2.54** (churn 27.7% vs 11.9%). Late >15 min: OR **1.62**. Slow support: **1.55**. Missing item: **1.47** | logistic regression, bootstrap CIs |
| 5 | **28.5% of first orders have at least one failure**, and those users churn at **18.4% vs 10.3%** | cohort of 12,000 |
| 6 | **Reviews confirm both stories.** 71.7% of reviews are 1-2★; hidden fees (20.5%), late delivery (17.5%), cold food (14.0%), missing items (11.5%) = 63.5% of all reviews | `charts/05` |

**Two different problems need two different fixes:** *conversion* (fee transparency) and *retention* (first-order reliability).

## Recommendation (RICE-ranked)

| Rank | Initiative | RICE | Targets |
|---|---|---|---|
| 1 | All-in price shown at cart (no checkout surprises) | 59.5 | Conversion |
| 2 | Instant refund for missing / cancelled items | 13.0 | Retention |
| 3 | Android checkout performance fixes | 12.6 | Conversion |
| 4 | Proactive delay alerts + auto-credit when >15 min late | 11.4 | Retention |

Estimated impact of closing **50%** of the friction/failure gap: **+2.1 pp checkout conversion** and **~139 extra retained users (≈₹1.3 lakh in days 31-90)** on this 12k-user cohort. Validate #1 with an A/B test (**9,440 sessions per arm** for a 2 pp lift at 80% power).

## Charts

| | |
|---|---|
| ![](charts/01_funnel.png) | ![](charts/02_checkout_friction.png) |
| ![](charts/03_cohort_retention.png) | ![](charts/05_review_themes.png) |
| ![](charts/06_rice.png) | |

## BA deliverables (`docs/`)

| Doc | What it shows |
|---|---|
| [`01_problem_statement.md`](docs/01_problem_statement.md) | Problem framing, stakeholders, scope, success definition |
| [`02_user_research_synthesis.md`](docs/02_user_research_synthesis.md) | Review mining, themes, personas |
| [`03_prioritisation.md`](docs/03_prioritisation.md) | RICE method, scores, why the ranking holds |
| [`04_user_stories.md`](docs/04_user_stories.md) | 8 user stories with acceptance criteria (Gherkin) |
| [`05_metrics_and_experiment_plan.md`](docs/05_metrics_and_experiment_plan.md) | North Star, metric tree, A/B test design, guardrails |
| [`06_roadmap_and_risks.md`](docs/06_roadmap_and_risks.md) | 90-day roadmap, risks, dependencies |
| [`executive_summary.md`](docs/executive_summary.md) | One-page version for leadership |

## Method

- **Funnel:** 90,000 sessions (Jul-Dec 2025) through open -> search -> cart -> checkout -> paid.
- **Cohort retention:** signup-month cohorts, % ordering in each month since signup.
- **Churn model:** for users whose first order was before 30 Sep 2025, *churned* = no order 31-90 days after first order. Logistic regression on first-order experience flags; 95% CIs from 150 bootstrap resamples.
- **Review mining:** keyword theme classifier on 2,200 reviews (90.7% agreement with the generator's hidden labels).
- **Prioritisation:** RICE, with Reach computed from the data and Impact anchored to the churn/conversion effects above.

## Repo structure

```
├── README.md
├── requirements.txt
├── data/        users, orders, sessions, app_reviews (CSV)
├── src/         generate_data.py, analysis.py
├── charts/      6 PNGs
├── outputs/     findings.json, rice, odds ratios, cohorts, scenarios
└── docs/        BA documents
```

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py   # optional; CSVs included
python src/analysis.py
```

## Data note

All data is **synthetic** (seeded simulation of a fictional app). Effects were built into the simulation, so the numbers illustrate the *method and the thinking*, not real-world benchmarks. Replace the CSVs with a real product's event data (same columns) and re-run to get real findings.

## Tools

Python (pandas, scikit-learn, SciPy, matplotlib) · Logistic regression · Cohort & funnel analysis · Text mining · RICE · User stories (Gherkin) · A/B test design
