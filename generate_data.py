"""Synthetic data for a fictional food-delivery app, QuickBite. Fixed seed, fully reproducible.
Outputs: users, orders, sessions (funnel), reviews."""
import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(7)
OUT = Path(__file__).resolve().parent.parent / "data"; OUT.mkdir(exist_ok=True)
N_USERS = 12000
OBS_END = pd.Timestamp("2025-12-31")

# ---------------- users
users = pd.DataFrame({
    "user_id": [f"U{i:05d}" for i in range(N_USERS)],
    "signup_date": pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 181, N_USERS), unit="D"),
    "channel": rng.choice(["Organic", "Paid social", "Referral", "Influencer"], N_USERS, p=[.38, .30, .20, .12]),
    "city_tier": rng.choice(["Tier 1", "Tier 2", "Tier 3"], N_USERS, p=[.5, .33, .17]),
    "platform": rng.choice(["Android", "iOS"], N_USERS, p=[.72, .28]),
})
base_rate = np.clip(rng.lognormal(-1.0, 0.6, N_USERS), 0.08, 1.6)      # orders per week
loyalty = np.ones(N_USERS)
late_p = users.city_tier.map({"Tier 1": .20, "Tier 2": .26, "Tier 3": .34}).values

# ---------------- orders (sequential simulation: bad experiences erode future ordering)
rows = []
for i in range(N_USERS):
    u, L, d0 = users.user_id[i], 1.0, users.signup_date[i]
    first = True
    for w in range(0, 26):
        day = d0 + pd.Timedelta(days=int(w * 7 + rng.integers(0, 7)))
        if day > OBS_END: break
        p = 0.85 if first else min(base_rate[i] * L, 0.95)           # nearly all users try once
        if rng.random() > p:
            L *= 0.985; continue
        promised = int(rng.choice([25, 30, 35, 40, 45]))
        is_late = rng.random() < late_p[i]
        delivery = promised + (int(rng.gamma(3, 6)) + 8 if is_late else -int(rng.integers(0, 8)))
        value = float(np.clip(rng.lognormal(5.75, .45), 120, 1800).round(0))
        fee = float(rng.choice([0, 19, 29, 39, 49, 59], p=[.12, .12, .2, .24, .2, .12]))
        disc = float(round(value * rng.choice([0, 0, .1, .2], p=[.4, .2, .25, .15]), 0))
        cancelled = rng.random() < (0.035 + 0.02 * is_late)
        missing = (not cancelled) and rng.random() < 0.07
        ticket = cancelled or missing or (is_late and rng.random() < .25)
        res_hrs = float(round(rng.gamma(2, 9), 1)) if ticket else np.nan
        rows.append((u, day, promised, delivery, value, fee, disc, cancelled, missing, ticket, res_hrs, first))
        # experience effect on loyalty
        if cancelled: L *= 0.62
        if is_late and delivery - promised > 15: L *= 0.80
        if missing: L *= 0.78
        if ticket and res_hrs > 24: L *= 0.75
        if fee >= 49: L *= 0.94
        if not (cancelled or missing or is_late): L = min(L * 1.04, 1.15)
        L *= 0.985; first = False
orders = pd.DataFrame(rows, columns=["user_id", "order_date", "promised_mins", "delivery_mins", "order_value", "delivery_fee",
                                      "discount", "cancelled", "missing_item", "support_ticket", "ticket_resolution_hrs", "is_first_order"])
orders = orders.sort_values("order_date").reset_index(drop=True)
orders.insert(0, "order_id", [f"ORD{i:06d}" for i in range(len(orders))])

# ---------------- sessions: funnel
N_SESS = 90000
fee = rng.choice([0, 19, 29, 39, 49, 59], N_SESS, p=[.12, .12, .2, .24, .2, .12])
eta = rng.choice([25, 30, 35, 40, 45, 55, 65], N_SESS, p=[.1, .2, .22, .2, .14, .09, .05])
platform = rng.choice(["Android", "iOS"], N_SESS, p=[.72, .28])
s_search = rng.random(N_SESS) < 0.78
s_cart = s_search & (rng.random(N_SESS) < 0.43)
s_checkout = s_cart & (rng.random(N_SESS) < 0.69)
p_pay = np.clip(0.80 - 0.0045 * fee - 0.0035 * np.maximum(eta - 35, 0) - 0.04 * (platform == "Android"), 0.2, .95)
s_paid = s_checkout & (rng.random(N_SESS) < p_pay)
sessions = pd.DataFrame({"session_id": [f"S{i:06d}" for i in range(N_SESS)],
    "session_date": pd.Timestamp("2025-07-01") + pd.to_timedelta(rng.integers(0, 184, N_SESS), unit="D"),
    "platform": platform, "app_open": 1, "searched": s_search.astype(int), "added_to_cart": s_cart.astype(int),
    "reached_checkout": s_checkout.astype(int), "paid": s_paid.astype(int),
    "fee_shown_inr": np.where(s_checkout, fee, np.nan), "eta_shown_mins": np.where(s_checkout, eta, np.nan)})

# ---------------- reviews (template based, theme-tagged)
T = {
 "late_delivery": (["Order arrived {m} minutes late, food was cold and nobody told me.", "Delivery took forever. The ETA kept changing and it showed up an hour later.", "Always late in the evening. I stopped ordering for lunch at the office.", "Promised 30 min, got it in 70. Never again."], (1, 2)),
 "hidden_fees": (["Delivery fee and platform charges appeared only at checkout. Food cost 200, paid 340.", "Surprise taxes and surge fee at the last step. Felt cheated.", "Price in the cart jumped when I hit pay. Please show the full price early.", "So many extra charges! The menu price means nothing."], (1, 2)),
 "missing_items": (["One item missing from my order and I still paid in full.", "Received the wrong dish, half the order was missing.", "Missing items again. Third time this month."], (1, 2)),
 "bad_support": (["Support took two days to reply about my refund. Useless chatbot.", "Raised a complaint, got copy paste replies and no refund.", "Customer care closed my ticket without solving anything."], (1, 2)),
 "cold_food": (["Food arrived cold and soggy, packaging was poor.", "Fries were stale and the curry had leaked everywhere."], (2, 3)),
 "app_bugs": (["App crashed on payment and I got charged twice.", "Search is slow and the app freezes on my phone.", "Coupon would not apply and the app kept logging me out."], (2, 3)),
 "good_offers": (["Great discounts on first order, loved the coupons!", "Nice offers and cashback, saves a lot of money.", "Best deals compared to other apps."], (4, 5)),
 "fast_delivery": (["Super fast delivery, hot food in 20 minutes.", "Arrived before time, rider was polite. Very happy.", "Quick and reliable. Tracking was accurate."], (4, 5)),
 "variety": (["Huge variety of restaurants, easy to find what I want.", "Love the choice of cuisines and clean app design."], (4, 5)),
}
themes = list(T); tp = np.array([.24, .18, .12, .11, .08, .07, .09, .08, .03]); tp /= tp.sum()
rev = []
for i in range(2200):
    th = rng.choice(themes, p=tp); tmpl = rng.choice(T[th][0]); lo, hi = T[th][1]
    text = tmpl.format(m=int(rng.integers(20, 75)))
    rev.append((f"R{i:05d}", pd.Timestamp("2025-03-01") + pd.Timedelta(days=int(rng.integers(0, 300))),
                int(rng.integers(lo, hi + 1)), rng.choice(["Android", "iOS"], p=[.72, .28]), text, th))
reviews = pd.DataFrame(rev, columns=["review_id", "review_date", "rating", "platform", "review_text", "_true_theme"])

for df, col in [(users, "signup_date"), (orders, "order_date"), (sessions, "session_date"), (reviews, "review_date")]:
    df[col] = df[col].dt.strftime("%Y-%m-%d")
users.to_csv(OUT / "users.csv", index=False); orders.to_csv(OUT / "orders.csv", index=False)
sessions.to_csv(OUT / "sessions.csv", index=False); reviews.drop(columns="_true_theme").to_csv(OUT / "app_reviews.csv", index=False)
reviews[["review_id", "_true_theme"]].to_csv(OUT / "_review_theme_ground_truth.csv", index=False)
print({"users": len(users), "orders": len(orders), "sessions": len(sessions), "reviews": len(reviews)})
