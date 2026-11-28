"""QuickBite case study: funnel, retention, churn drivers, review themes, RICE prioritisation, impact + A/B sizing."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent
D, CH, OUT = ROOT/"data", ROOT/"charts", ROOT/"outputs"
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": .25, "font.size": 10, "axes.titleweight": "bold"})
BLUE, RED, GREY, GREEN, ORANGE = "#2f5d8a", "#c0392b", "#9aa5b1", "#2e8b57", "#e67e22"
F = {}

users = pd.read_csv(D/"users.csv", parse_dates=["signup_date"])
orders = pd.read_csv(D/"orders.csv", parse_dates=["order_date"])
sess = pd.read_csv(D/"sessions.csv"); rev = pd.read_csv(D/"app_reviews.csv")

# ================= 1. FUNNEL
stages = ["app_open", "searched", "added_to_cart", "reached_checkout", "paid"]
labels = ["App open", "Searched", "Added to cart", "Reached checkout", "Paid"]
counts = [int(sess[s].sum()) for s in stages]
step = [None] + [100 * counts[i] / counts[i - 1] for i in range(1, 5)]
fig, ax = plt.subplots(figsize=(8, 4))
b = ax.barh(labels[::-1], counts[::-1], color=BLUE)
for i, (c, s) in enumerate(zip(counts[::-1], step[::-1])):
    ax.text(c + 800, i, f"{c:,}" + (f"  ({s:.0f}% of prior step)" if s else ""), va="center", fontsize=9)
ax.set_xlim(0, max(counts) * 1.5); ax.set_title("Session funnel: biggest leaks are Search->Cart and Checkout->Paid")
fig.tight_layout(); fig.savefig(CH/"01_funnel.png"); plt.close(fig)
F["funnel"] = dict(zip(stages, counts)); F["step_conv_pct"] = {labels[i]: round(step[i], 1) for i in range(1, 5)}
F["overall_conv_pct"] = round(100 * counts[-1] / counts[0], 1)
F["checkout_abandon_pct"] = round(100 - step[4], 1)

# ================= 2. CHECKOUT FRICTION
co = sess[sess.reached_checkout == 1].copy()
co["fee_band"] = pd.cut(co.fee_shown_inr, [-1, 0, 29, 39, 100], labels=["Free", "₹19-29", "₹39", "₹49-59"])
co["eta_band"] = pd.cut(co.eta_shown_mins, [0, 30, 40, 50, 100], labels=["≤30", "31-40", "41-50", ">50 min"])
by_fee, by_eta = co.groupby("fee_band", observed=True).paid.mean() * 100, co.groupby("eta_band", observed=True).paid.mean() * 100
by_plat = co.groupby("platform").paid.mean() * 100
fig, axs = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
for ax, ser, t in [(axs[0], by_fee, "Delivery fee shown"), (axs[1], by_eta, "ETA shown")]:
    bb = ax.bar(ser.index.astype(str), ser.values, color=[GREEN, BLUE, ORANGE, RED]); ax.bar_label(bb, fmt="%.0f%%"); ax.set_title(t)
axs[0].set_ylabel("Checkout -> paid conversion (%)"); axs[0].set_ylim(0, 100)
fig.suptitle("Fees and ETA at checkout drive abandonment", fontweight="bold"); fig.tight_layout(); fig.savefig(CH/"02_checkout_friction.png"); plt.close(fig)
F["paid_by_fee"] = by_fee.round(1).to_dict(); F["paid_by_eta"] = by_eta.round(1).to_dict(); F["paid_by_platform"] = by_plat.round(1).to_dict()
base_p = co.paid.mean()
hi = co[(co.fee_shown_inr >= 49) | (co.eta_shown_mins > 50)]; lo = co.drop(hi.index)
F["high_friction_share_pct"] = round(100 * len(hi) / len(co), 1)
F["high_friction_paid_pct"], F["low_friction_paid_pct"] = round(100 * hi.paid.mean(), 1), round(100 * lo.paid.mean(), 1)

# ================= 3. COHORT RETENTION
o = orders.merge(users[["user_id", "signup_date"]], on="user_id")
o["m_since"] = ((o.order_date.dt.year - o.signup_date.dt.year) * 12 + o.order_date.dt.month - o.signup_date.dt.month)
users["cohort"] = users.signup_date.dt.to_period("M").astype(str)
size = users.groupby("cohort").size()
act = o[o.m_since.between(0, 5)].assign(cohort=lambda x: x.signup_date.dt.to_period("M").astype(str)).groupby(["cohort", "m_since"]).user_id.nunique().unstack()
ret = act.div(size, axis=0) * 100
fig, ax = plt.subplots(figsize=(7, 3.8)); im = ax.imshow(ret.values, cmap="Blues", vmin=0, vmax=100, aspect="auto")
ax.set_xticks(range(6), [f"M{i}" for i in range(6)]); ax.set_yticks(range(len(ret)), ret.index); ax.grid(False)
for i in range(ret.shape[0]):
    for j in range(ret.shape[1]): ax.text(j, i, f"{ret.values[i, j]:.0f}%", ha="center", va="center", color="white" if ret.values[i, j] > 55 else "black")
ax.set_title("Monthly cohort retention (% of cohort ordering)"); ax.set_xlabel("Months since signup"); fig.colorbar(im, shrink=.8)
fig.tight_layout(); fig.savefig(CH/"03_cohort_retention.png"); plt.close(fig)
ret.round(1).to_csv(OUT/"cohort_retention.csv")
F["retention_m1_pct"], F["retention_m3_pct"], F["retention_m5_pct"] = [round(float(ret[m].mean()), 1) for m in (1, 3, 5)]

# ================= 4. CHURN DRIVERS (first-order experience -> churn)
o = orders.sort_values(["user_id", "order_date"]).copy(); o["rn"] = o.groupby("user_id").cumcount() + 1
first = o[(o.rn == 1) & (o.order_date <= "2025-09-30")].copy()
later = o.merge(first[["user_id", "order_date"]].rename(columns={"order_date": "d0"}), on="user_id")
later["days"] = (later.order_date - later.d0).dt.days
ret_users = set(later[later.days.between(31, 90)].user_id)
first["churned"] = (~first.user_id.isin(ret_users)).astype(int)
first["late15"] = ((first.delivery_mins - first.promised_mins) > 15).astype(int)
first["cancelled_f"] = first.cancelled.astype(int); first["missing_f"] = first.missing_item.astype(int)
first["slow_support"] = ((first.support_ticket) & (first.ticket_resolution_hrs > 24)).astype(int)
first["high_fee"] = (first.delivery_fee >= 49).astype(int); first["used_promo"] = (first.discount > 0).astype(int)
feat = ["late15", "cancelled_f", "missing_f", "slow_support", "high_fee", "used_promo"]
nice = {"late15": "Late >15 min", "cancelled_f": "Order cancelled", "missing_f": "Missing item", "slow_support": "Support >24h to resolve", "high_fee": "Delivery fee ≥ ₹49", "used_promo": "Used a promo"}
X, y = first[feat].values, first.churned.values
def fit(Xs, ys): return LogisticRegression(C=1e6, max_iter=500).fit(Xs, ys).coef_[0]
coef = fit(X, y); rng = np.random.default_rng(0)
bs = np.array([fit(X[idx], y[idx]) for idx in (rng.integers(0, len(y), len(y)) for _ in range(150))])
orr = pd.DataFrame({"driver": [nice[f] for f in feat], "odds_ratio": np.exp(coef), "lo": np.exp(np.percentile(bs, 2.5, 0)), "hi": np.exp(np.percentile(bs, 97.5, 0)),
                    "share_of_first_orders_pct": [100 * first[f].mean() for f in feat],
                    "churn_if_present_pct": [100 * first[first[f] == 1].churned.mean() for f in feat],
                    "churn_if_absent_pct": [100 * first[first[f] == 0].churned.mean() for f in feat]}).sort_values("odds_ratio")
orr.round(2).to_csv(OUT/"churn_drivers_odds_ratios.csv", index=False)
fig, ax = plt.subplots(figsize=(7.5, 3.8)); yy = np.arange(len(orr))
ax.errorbar(orr.odds_ratio, yy, xerr=[orr.odds_ratio - orr.lo, orr.hi - orr.odds_ratio], fmt="o", color=BLUE, capsize=3)
ax.axvline(1, color=GREY, ls="--"); ax.set_yticks(yy, orr.driver); ax.set_xlabel("Odds ratio for churning (95% CI); >1 = more churn")
ax.set_title("What in the first order predicts churn?"); fig.tight_layout(); fig.savefig(CH/"04_churn_drivers.png"); plt.close(fig)
F["first_order_cohort"] = len(first); F["churn_rate_pct"] = round(100 * first.churned.mean(), 1)
F["drivers"] = orr.round(2).set_index("driver").to_dict("index")
bad = first[(first.late15 == 1) | (first.cancelled_f == 1) | (first.missing_f == 1) | (first.slow_support == 1)]
good = first.drop(bad.index)
F["bad_first_share_pct"], F["bad_first_churn_pct"], F["good_first_churn_pct"] = round(100 * len(bad) / len(first), 1), round(100 * bad.churned.mean(), 1), round(100 * good.churned.mean(), 1)

# ================= 5. REVIEW THEMES (keyword classifier)
KW = {"late_delivery": r"late|forever|eta|hour later|minutes?|never again|promised", "hidden_fees": r"fee|charge|tax|price|cheated",
      "missing_items": r"missing|wrong dish", "bad_support": r"support|refund|complaint|customer care|ticket",
      "cold_food": r"cold|soggy|stale|leaked", "app_bugs": r"crash|freez|slow|logging|coupon would not",
      "good_offers": r"discount|offer|coupon|deals|cashback", "fast_delivery": r"fast|quick|before time|accurate",
      "variety": r"variety|choice|cuisines"}
ORDER = ["missing_items", "hidden_fees", "bad_support", "app_bugs", "cold_food", "fast_delivery", "variety", "good_offers", "late_delivery"]
def theme(t):
    t = t.lower()
    for k in ORDER:
        if re.search(KW[k], t): return k
    return "other"
rev["theme"] = rev.review_text.map(theme)
truth = pd.read_csv(D/"_review_theme_ground_truth.csv"); acc = (rev.theme.values == truth._true_theme.values).mean()
th = rev.groupby("theme").agg(reviews=("review_id", "count"), avg_rating=("rating", "mean")).sort_values("reviews")
th["share_pct"] = 100 * th.reviews / len(rev); th.round(2).to_csv(OUT/"review_themes.csv")
fig, ax = plt.subplots(figsize=(8, 4.2)); cols = [GREEN if r >= 4 else RED if r < 2.6 else ORANGE for r in th.avg_rating]
bb = ax.barh(th.index.str.replace("_", " "), th.share_pct, color=cols)
for i, (s, r) in enumerate(zip(th.share_pct, th.avg_rating)): ax.text(s + .3, i, f"{s:.0f}%  (★{r:.1f})", va="center", fontsize=9)
ax.set_xlim(0, th.share_pct.max() * 1.3); ax.set_title("What users talk about in app reviews (n=2,200)"); ax.set_xlabel("% of reviews")
fig.tight_layout(); fig.savefig(CH/"05_review_themes.png"); plt.close(fig)
neg = th[th.avg_rating < 3]; F["review_themes"] = th.round(1).to_dict("index"); F["negative_review_share_pct"] = round(100 * (rev.rating <= 2).mean(), 1)
F["top4_complaint_share_pct"] = round(float(neg.sort_values("reviews", ascending=False).head(4).share_pct.sum()), 1); F["classifier_accuracy_pct"] = round(100 * acc, 1)

# ================= 6. RICE
fo = orders[orders.is_first_order]
reach = {"late": 100 * ((fo.delivery_mins - fo.promised_mins) > 15).mean(), "cancel_missing": 100 * (fo.cancelled | fo.missing_item).mean(),
         "support": 100 * ((fo.support_ticket) & (fo.ticket_resolution_hrs > 24)).mean(),
         "fee_exposed": 100 * (co.fee_shown_inr >= 39).mean(),          # share of checkout sessions facing a >= Rs39 fee
         "android": 100 * (sess.platform == "Android").mean(), "all_search": 100 * counts[1] / counts[0]}
rice = pd.DataFrame([
 ("All-in price at cart (fees shown up front, no checkout surprises)", reach["fee_exposed"], 2.0, .80, 1.5),
 ("Proactive delay alerts + automatic credit when >15 min late", reach["late"], 2.0, .70, 2.5),
 ("Instant refund for missing / cancelled items (no ticket needed)", reach["cancel_missing"], 3.0, .80, 2.0),
 ("24-hour support resolution SLA + status tracker", reach["support"], 2.0, .70, 3.0),
 ("Android checkout performance fixes", reach["android"], 0.25, .70, 1.0),
 ("Personalised restaurant recommendations", reach["all_search"], 0.5, .50, 4.0),
 ("Referral bonus for existing users", 20.0, 0.5, .50, 1.0)],
 columns=["initiative", "reach_pct_of_users", "impact_0.25_to_3", "confidence", "effort_person_months"])
rice["rice_score"] = rice.reach_pct_of_users * rice["impact_0.25_to_3"] * rice.confidence / rice.effort_person_months
rice = rice.sort_values("rice_score", ascending=False).round(2); rice.to_csv(OUT/"rice_prioritisation.csv", index=False)
fig, ax = plt.subplots(figsize=(9, 4)); r = rice.iloc[::-1]
ax.barh([s[:58] for s in r.initiative], r.rice_score, color=[GREEN if i >= len(r) - 3 else GREY for i in range(len(r))])
ax.set_title("RICE prioritisation: top 3 in green"); ax.set_xlabel("RICE score"); fig.tight_layout(); fig.savefig(CH/"06_rice.png"); plt.close(fig)
F["rice_top3"] = rice.initiative.head(3).tolist()

# ================= 7. IMPACT + A/B SIZING
n_users = len(users); churn_gap = (F["bad_first_churn_pct"] - F["good_first_churn_pct"]) / 100
bad_n = F["bad_first_share_pct"] / 100 * F["first_order_cohort"]
post = later[later.days.between(31, 90)]; ord_per_retained = len(post) / post.user_id.nunique(); aov = orders.order_value.mean()
scen = []
for fix in (.25, .5):
    retained = bad_n * churn_gap * fix
    d_rev = retained * ord_per_retained * aov
    gap_conv = (F["low_friction_paid_pct"] - F["high_friction_paid_pct"]) / 100
    extra_paid = len(hi) / len(co) * gap_conv * fix * 100         # pp uplift in overall checkout conversion
    scen.append({"fix_pct_of_gap": int(fix * 100), "users_retained": round(retained), "retention_revenue_inr": round(d_rev),
                 "checkout_conversion_uplift_pp": round(extra_paid, 1)})
scen = pd.DataFrame(scen); scen.to_csv(OUT/"impact_scenarios.csv", index=False); F["impact"] = scen.to_dict("records")
F["orders_per_retained_user_30_90d"], F["aov_inr"] = round(ord_per_retained, 2), round(float(aov))
p0, mde, a, pw = base_p, .02, .05, .80
n_arm = int(np.ceil(2 * (stats.norm.ppf(1 - a / 2) + stats.norm.ppf(pw)) ** 2 * p0 * (1 - p0) / mde ** 2))
F["ab_test"] = {"baseline_checkout_conv_pct": round(100 * p0, 1), "mde_pp": 2.0, "alpha": a, "power": pw, "sessions_per_arm": n_arm}
F["users"], F["orders"] = n_users, len(orders)
(OUT/"findings.json").write_text(json.dumps(F, indent=2, default=float)); print(json.dumps(F, indent=2, default=float))
