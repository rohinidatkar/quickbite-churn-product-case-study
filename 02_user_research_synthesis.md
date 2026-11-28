# 02. User Research Synthesis

Source: 2,200 app-store-style reviews (synthetic), classified into themes with a keyword model (90.7% agreement with hidden labels). See `outputs/review_themes.csv`.

## Theme breakdown
| Theme | % of reviews | Avg ★ |
|---|---|---|
| Hidden fees | 20.5 | 1.6 |
| Late delivery | 17.5 | 1.5 |
| Cold food | 14.0 | 2.0 |
| Missing items | 11.5 | 1.5 |
| Bad support | 10.6 | 1.5 |
| Good offers | 9.1 | 4.5 |
| Fast delivery | 8.6 | 4.5 |
| App bugs | 5.0 | 2.5 |
| Variety | 3.2 | 4.5 |

71.7% of reviews are 1-2★. The top four complaints make up 63.5% of all reviews.

## Key insights
1. **Price surprise is the #1 complaint** and matches the checkout funnel data: users leave when the total jumps.
2. **Delivery and order accuracy** (late, cold, missing) together make up 43% of reviews and map to the churn model's strongest drivers.
3. **Support is a multiplier:** slow resolution doubles churn, and users write about it explicitly.
4. **Positives are about price and speed**, so don't trade speed for margin blindly.

## Personas
**Priya, 27, Pune, office lunch orderer.** Orders 3x/week, notices total price changes, hates lateness at 1 pm because of meetings. *Needs:* accurate ETA, no surprises. *Churn trigger:* two late lunches in a row.

**Rahul, 21, Indore (Tier 2), student.** Orders on weekends with coupons, price-sensitive, on a mid-range Android phone. *Needs:* fast, light app; clear costs. *Churn trigger:* payment failure or a hidden fee.

**Meera, 38, Mumbai, family orders.** Orders large baskets, cares about missing items and refunds. *Needs:* completeness and quick resolution. *Churn trigger:* missing item plus slow support.

## Limitations
Reviews skew negative; keyword classification is approximate; no qualitative interviews. Recommended next step: 8-10 user interviews with lapsed users.
