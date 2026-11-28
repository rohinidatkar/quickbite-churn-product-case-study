# 05. Metrics and Experiment Plan

## North Star
**Weekly paying users who complete a successful order** (delivered, not cancelled, no refund needed).

## Metric tree
```mermaid
flowchart TD
  NS["North Star: successful weekly orders"] --> A["Acquisition: sessions"]
  NS --> C["Conversion: session -> paid"]
  NS --> R["Retention: users ordering again"]
  C --> C1["Checkout -> paid (59.7%)"]
  C --> C2["Search -> cart (42.9%)"]
  R --> R1["First-order failure rate (28.5%)"]
  R --> R2["Churn 31-90 days (12.6%)"]
  R1 --> R1a["Late >15 min (20.3%)"]
  R1 --> R1b["Cancelled (4.2%)"]
  R1 --> R1c["Missing item (6.6%)"]
  R1 --> R1d["Slow support >24h (3.9%)"]
```

## KPI definitions
| KPI | Definition | Baseline | Target |
|---|---|---|---|
| Checkout conversion | paid sessions ÷ sessions reaching checkout | 59.7% | 61.7% |
| First-order failure rate | first orders late >15 min, cancelled, missing, or support >24h ÷ first orders | 28.5% | 22% |
| 90-day churn (failed first order) | no order in days 31-90 | 18.4% | ≤ 14% |
| Support >24h rate | tickets unresolved after 24h ÷ tickets | see data | < 10% |

## Experiment 1: All-in price at cart
- **Hypothesis:** Showing the full price in the cart will increase checkout -> paid conversion by at least 2 pp.
- **Unit:** session (randomise by user_id to avoid contamination).
- **Variants:** Control (current), Treatment (itemised all-in price in cart).
- **Primary metric:** checkout -> paid conversion. **Baseline** 59.7%.
- **Sample size:** α = 0.05 (two-sided), power 80%, MDE 2 pp -> **9,440 checkout sessions per arm** (~18,900 total). At ~3,500 checkout sessions per month in this dataset's scale, plan about 5-6 months, or run on full production traffic (days).
- **Guardrails:** average order value (no drop > 3%), cart abandonment before checkout (no rise > 1 pp), support tickets about pricing.
- **Decision rule:** ship if primary metric is significantly positive and guardrails hold; iterate if lift is positive but below 1 pp; stop if negative.
- **Pitfalls:** novelty effect (run at least 2 full weeks), sample ratio mismatch check, avoid peeking.

## Experiment 2: Auto-credit and instant refund (retention bundle)
- **Hypothesis:** The bundle reduces 90-day churn among users with a failed first order from 18.4% to ≤ 14%.
- **Design:** user-level holdout (10% no-credit control), measured on first orders only.
- **Primary metric:** order in days 31-90. **Guardrail:** refund cost per order, abuse rate.
- **Note:** requires a longer window (90 days), so also track a leading indicator: reorder within 14 days.

## Impact estimate (from analysis, 12k-user cohort)
| Gap closed | Users retained | Retention revenue (days 31-90) | Checkout conversion |
|---|---|---|---|
| 25% | ~69 | ≈ ₹67k | +1.1 pp |
| 50% | ~139 | ≈ ₹1.34 lakh | +2.1 pp |

Cost side (refund credits, engineering) should be subtracted before a go decision; estimate it with Finance during the pilot.
