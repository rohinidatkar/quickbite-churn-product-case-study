# 03. Solution Options and Prioritisation

**Method:** RICE = (Reach × Impact × Confidence) ÷ Effort.
- **Reach:** % of users/sessions affected, computed from the data.
- **Impact:** 0.25 (minimal) to 3 (massive), anchored to effect sizes (e.g. cancellation OR 2.5 -> 3).
- **Confidence:** 50-100%. **Effort:** person-months (estimate).

| Rank | Initiative | Reach % | Impact | Conf. | Effort | RICE |
|---|---|---|---|---|---|---|
| 1 | All-in price at cart | 55.7 | 2.0 | 0.8 | 1.5 | **59.5** |
| 2 | Instant refund (missing / cancelled) | 10.8 | 3.0 | 0.8 | 2.0 | **13.0** |
| 3 | Android checkout performance | 72.2 | 0.25 | 0.7 | 1.0 | **12.6** |
| 4 | Delay alerts + auto-credit >15 min | 20.3 | 2.0 | 0.7 | 2.5 | **11.4** |
| 5 | Referral bonus | 20.0 | 0.5 | 0.5 | 1.0 | 5.0 |
| 6 | Personalised recommendations | 78.0 | 0.5 | 0.5 | 4.0 | 4.9 |
| 7 | 24h support SLA + tracker | 3.9 | 2.0 | 0.7 | 3.0 | 1.8 |

## Reading the table honestly
- **RICE favours wide-reach fixes.** Items 2, 4 and 7 have small reach but target the users most likely to churn (churn 18-28% vs 11-12%). Their value is concentrated, so treat them as a **retention bundle** rather than judging each alone.
- **Support SLA ranks last on RICE** (tiny reach, big effort) but slow resolution roughly doubles churn. Item 2 (instant refund) removes many tickets entirely, which is why it is ranked above a pure SLA programme.
- **Not recommended now:** personalised recommendations and referral bonus (low impact, no evidence they address the identified problems).

## Sensitivity
If the price-transparency impact is halved to 1.0, its RICE is still 29.7, so rank 1 holds. Ranks 2-4 sit within 15% of each other (11.4-13.0), so treat them as a tie and sequence by dependency and effort rather than by score.

## Decision
Build #1 first (fast, testable), run #2 and #4 as a "first-order reliability" bundle, and schedule #3 alongside.
