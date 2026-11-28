# 06. Roadmap and Risks

## 90-day roadmap
| Weeks | Deliverable | Owner | Depends on |
|---|---|---|---|
| 1-2 | Event instrumentation audit; baseline dashboard | Analytics | none |
| 2-5 | US-01 all-in price + A/B test live | Product, Eng | pricing service API |
| 4-8 | US-02 instant refund + abuse guardrails | Product, Ops, Finance | wallet service |
| 6-10 | US-03 delay alerts + auto credit | Eng, Ops | ETA prediction service |
| 8-12 | US-06 Android checkout performance | Android team | profiling results |
| 10-13 | Readout, decision, next-quarter plan | Analytics | experiment data |

## Risks and mitigations
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Refund / credit abuse | Medium | Medium | Per-user cap, risk scoring, audit reports |
| Showing total price lowers AOV or cart adds | Medium | Medium | Guardrail metrics, staged rollout |
| ETA service inaccurate -> wrong alerts | Medium | High | Alert only when confidence is high; monitor ETA error |
| Observational effects overstated | High | Medium | Pilot and A/B test before rollout |
| Support team overloaded by new flows | Low | Medium | Self-serve flows reduce tickets; monitor volume |

## Dependencies
Pricing service, wallet service, ETA prediction, experimentation platform, Support tooling.

## Open questions
1. What is the real cost of an instant refund per order (food cost vs margin)?
2. Can ops guarantee the ₹50 auto-credit is affordable in peak hours?
3. Are there regulatory requirements on fee display (consumer protection rules)?
