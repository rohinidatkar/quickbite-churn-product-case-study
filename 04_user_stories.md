# 04. User Stories and Acceptance Criteria

Format: *As a [persona], I want [capability], so that [benefit].* Priority uses MoSCoW. Each story links to evidence in the analysis.

---
### US-01 All-in price on the cart (Must)
As **Priya**, I want to see the full price including fees and taxes in my cart, so that I am not surprised at checkout.
*Evidence: checkout conversion 73.7% (free) -> 52.6% (₹49-59); hidden fees = 20.5% of reviews.*

```gherkin
Scenario: Total price is visible before checkout
  Given I have items in my cart
  When I open the cart
  Then I see item total, delivery fee, platform fee, taxes and discount as separate lines
  And the "Total payable" equals the amount charged at payment

Scenario: Price never increases at payment
  Given I saw "Total payable" of ₹340 in my cart
  When I tap "Pay"
  Then I am charged ₹340 or less
```

### US-02 Instant refund for missing items (Must)
As **Meera**, I want to report a missing item in two taps and receive an instant refund credit, so that I do not need to raise a ticket.
*Evidence: missing item OR 1.47; 11.5% of reviews.*

```gherkin
Scenario: Instant credit for a missing item
  Given my order was delivered within the last 2 hours
  When I select the missing item and tap "Refund"
  Then the item price is credited to my wallet within 1 minute
  And no support ticket is required
```
- AC: abuse guardrail: max 2 instant refunds per user per 30 days; further requests route to support.

### US-03 Automatic credit for late orders (Must)
As **Priya**, I want to be notified and credited when my order will be more than 15 minutes late, so that I can plan and feel respected.
*Evidence: late >15 min OR 1.62; 17.5% of reviews.*

```gherkin
Scenario: Proactive delay alert
  Given my order's predicted arrival exceeds the promised time by 10 minutes
  Then I receive a push notification with the new ETA

Scenario: Auto credit when very late
  Given my order is delivered more than 15 minutes after the promised time
  Then ₹50 credit is added to my wallet automatically
  And I receive a confirmation message
```

### US-04 Cancellation recovery (Should)
As **Rahul**, I want a re-order option with a coupon when my order is cancelled, so that I still get my meal.
*Evidence: cancelled first order OR 2.54, the strongest churn driver.*
- AC: cancelled-order screen shows "Reorder from another restaurant" with a ₹75 coupon valid 24 hours.
- AC: coupon auto-applies at checkout; tracked as `recovery_coupon_redeemed`.

### US-05 Support status tracker (Should)
As **Meera**, I want to see the status and expected resolution time of my complaint, so that I am not left guessing.
- AC: every ticket shows state (Received / In progress / Resolved) and an ETA.
- AC: tickets unresolved after 24 hours escalate to a senior agent and notify the user.

### US-06 Lightweight Android checkout (Should)
As **Rahul**, I want the checkout page to load quickly on my mid-range phone, so that payment does not fail or freeze.
*Evidence: Android checkout conversion 58.9% vs iOS 62.0%.*
- AC: checkout screen loads in under 2 seconds on a mid-range Android device on 4G (p75).
- AC: payment-step crash rate below 0.3% of sessions.

### US-07 Accurate ETA display (Could)
As **Priya**, I want the ETA shown at checkout to reflect real kitchen and rider conditions, so that I can trust it.
- AC: ETA error (|actual − shown|) median under 5 minutes.

### US-08 Fee transparency messaging for long ETAs (Could)
As **Rahul**, I want to be offered a cheaper or faster alternative when the ETA is above 50 minutes, so that I do not abandon the order.
- AC: orders with ETA > 50 min show "Faster options nearby" with at least 3 restaurants having ETA ≤ 35 min.

---
## Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-01 | Price shown in cart must be computed by the same service as the payment total |
| NFR-02 | Wallet credits must post in under 60 seconds and be auditable |
| NFR-03 | All experiment events logged with user_id, variant, timestamp |
