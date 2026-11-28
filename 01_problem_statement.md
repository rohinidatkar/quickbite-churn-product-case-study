# 01. Problem Statement

## Context
QuickBite acquired 12,000 users in H1 2025 through organic, paid social, referral and influencer channels. Acquisition cost is rising while order growth is flat.

## Problem statement
> New users are lost at two points: **at checkout** (40.3% of users who reach it don't pay) and **after a poor first order** (users with a failed first order churn at 18.4% vs 10.3%). We do not know which fixes deliver the most retained revenue per engineering month.

## Business questions
1. Where does the session funnel leak most, and why?
2. Which first-order experiences predict churn?
3. What do users say they dislike?
4. Which initiatives should be built first?

## Stakeholders
| Stakeholder | Interest | Influence |
|---|---|---|
| Head of Product | Conversion, retention roadmap | High |
| Head of Operations | Delivery reliability, refunds | High |
| Customer Support lead | Ticket volume, resolution time | Medium |
| Engineering lead | Effort, Android performance | High |
| Finance | Refund cost, discount spend | Medium |
| Marketing | CAC payback | Medium |

## Scope
**In:** funnel, first-order experience, support, price transparency.
**Out:** restaurant-partner onboarding, rider payouts, new cities.

## Success definition
- Checkout -> paid conversion +2 pp (59.7% -> 61.7%)
- Churn of users with a failed first order cut from 18.4% toward 10-14%
- No increase in refund cost above agreed budget (guardrail)

## Assumptions
- Session and order data are complete for the period.
- First-order experience is a reasonable early signal of lifetime behaviour.
- Observational findings will be confirmed via A/B test before full rollout.
