"""
AI Creative Attribute and ROAS Budget Reallocation Analyser
SIMULATED DATA ONLY. Fixed seed. No real Zocket or advertiser data.
Question: which AI creative attributes convert for SMB advertisers, and what
happens to blended ROAS if budget moves from weak creatives to strong ones?
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 20261223
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent
N_ADVERTISERS = 420
CREATIVES_PER_ADVERTISER = 3

verticals = ["Restaurant and Cafe", "Salon and Beauty", "Coaching and Education",
             "Retail and Fashion", "Clinic and Healthcare", "Home Services"]
formats = ["UGC-style video", "Product demo video", "Static image", "Carousel"]
hooks = ["Offer-led", "Problem-led", "Testimonial", "Price-led"]
ctas = ["WhatsApp", "Shop Now", "Call Now", "Learn More"]
languages = ["Hinglish", "Hindi", "English"]

# True (simulated) attribute effects on click and conversion propensity.
fmt_ctr = {"UGC-style video": 1.45, "Product demo video": 1.25, "Static image": 0.80, "Carousel": 0.95}
fmt_cvr = {"UGC-style video": 1.30, "Product demo video": 1.15, "Static image": 0.85, "Carousel": 0.95}
hook_ctr = {"Offer-led": 1.35, "Problem-led": 1.10, "Testimonial": 1.15, "Price-led": 1.20}
hook_cvr = {"Offer-led": 1.25, "Problem-led": 1.05, "Testimonial": 1.20, "Price-led": 0.90}
cta_cvr = {"WhatsApp": 1.40, "Shop Now": 1.10, "Call Now": 1.05, "Learn More": 0.70}
lang_ctr = {"Hinglish": 1.20, "Hindi": 1.10, "English": 0.92}
vert_aov = {"Restaurant and Cafe": 650, "Salon and Beauty": 1200, "Coaching and Education": 4500,
            "Retail and Fashion": 1500, "Clinic and Healthcare": 2000, "Home Services": 2500}
vert_cpm = {"Restaurant and Cafe": 140, "Salon and Beauty": 160, "Coaching and Education": 260,
            "Retail and Fashion": 180, "Clinic and Healthcare": 240, "Home Services": 220}
vert_base_cvr = {"Restaurant and Cafe": 0.022, "Salon and Beauty": 0.018, "Coaching and Education": 0.008,
                 "Retail and Fashion": 0.014, "Clinic and Healthcare": 0.012, "Home Services": 0.013}

rows = []
cid = 0
for adv in range(1, N_ADVERTISERS + 1):
    vertical = rng.choice(verticals, p=[0.22, 0.18, 0.16, 0.18, 0.12, 0.14])
    adv_quality = rng.lognormal(0, 0.35)          # advertiser-level offer / landing quality
    monthly_budget = rng.lognormal(np.log(18000), 0.65)
    for _ in range(CREATIVES_PER_ADVERTISER):
        cid += 1
        fmt = rng.choice(formats, p=[0.30, 0.25, 0.30, 0.15])
        hook = rng.choice(hooks, p=[0.30, 0.25, 0.20, 0.25])
        cta = rng.choice(ctas, p=[0.35, 0.25, 0.20, 0.20])
        lang = rng.choice(languages, p=[0.40, 0.30, 0.30])
        offer_shown = bool(rng.random() < (0.75 if hook in ("Offer-led", "Price-led") else 0.35))
        spend = monthly_budget / CREATIVES_PER_ADVERTISER * rng.lognormal(0, 0.45)
        cpm = vert_cpm[vertical] * rng.lognormal(0, 0.25)
        impressions = int(spend / cpm * 1000)
        ctr = 0.011 * fmt_ctr[fmt] * hook_ctr[hook] * lang_ctr[lang] * (1.12 if offer_shown else 0.94)
        ctr = float(np.clip(ctr * rng.lognormal(0, 0.22), 0.001, 0.06))
        clicks = int(rng.binomial(max(impressions, 1), ctr))
        cvr = vert_base_cvr[vertical] * fmt_cvr[fmt] * hook_cvr[hook] * cta_cvr[cta] * adv_quality
        cvr = float(np.clip(cvr * rng.lognormal(0, 0.25), 0.001, 0.35))
        conversions = int(rng.binomial(max(clicks, 0), cvr)) if clicks else 0
        aov = vert_aov[vertical] * rng.lognormal(0, 0.20)
        revenue = conversions * aov
        rows.append(dict(
            data_label="SIMULATED", creative_id=f"SIM-CR-{cid:04d}",
            advertiser_id=f"SIM-ADV-{adv:04d}", vertical=vertical, creative_format=fmt,
            hook_type=hook, cta=cta, language=lang, offer_shown=offer_shown,
            spend_inr=round(spend, 2), impressions=impressions, clicks=clicks,
            conversions=conversions, avg_order_value_inr=round(aov, 2),
            attributed_revenue_inr=round(revenue, 2),
            ctr_pct=round(clicks / impressions * 100, 3) if impressions else 0,
            click_to_conversion_pct=round(conversions / clicks * 100, 3) if clicks else 0,
            cpc_inr=round(spend / clicks, 2) if clicks else np.nan,
            cpa_inr=round(spend / conversions, 2) if conversions else np.nan,
            roas=round(revenue / spend, 3) if spend else 0,
        ))

df = pd.DataFrame(rows)
df.to_csv(OUT / "simulated_creatives.csv", index=False)

def agg(group_cols):
    g = df.groupby(group_cols).agg(
        creatives=("creative_id", "count"), spend_inr=("spend_inr", "sum"),
        impressions=("impressions", "sum"), clicks=("clicks", "sum"),
        conversions=("conversions", "sum"), revenue_inr=("attributed_revenue_inr", "sum")).reset_index()
    g["ctr_pct"] = g.clicks / g.impressions * 100
    g["click_to_conversion_pct"] = g.conversions / g.clicks * 100
    g["cpc_inr"] = g.spend_inr / g.clicks
    g["cpa_inr"] = g.spend_inr / g.conversions
    g["roas"] = g.revenue_inr / g.spend_inr
    g.insert(0, "data_label", "SIMULATED")
    return g.round(3)

attr_frames = []
for dim in ["creative_format", "hook_type", "cta", "language", "offer_shown", "vertical"]:
    a = agg([dim]).rename(columns={dim: "attribute_value"})
    a.insert(1, "attribute", dim)
    attr_frames.append(a)
attribute_perf = pd.concat(attr_frames, ignore_index=True)
attribute_perf.to_csv(OUT / "attribute_performance.csv", index=False)

matrix = agg(["creative_format", "cta"]).sort_values("roas", ascending=False)
matrix.to_csv(OUT / "format_cta_matrix.csv", index=False)

# OLS on log(ROAS + 0.1) with dummies, to separate attribute signal from vertical mix.
work = df.copy()
work["log_roas"] = np.log(work.roas + 0.1)
work["log_spend"] = np.log(work.spend_inr)
dummies = pd.get_dummies(work[["creative_format", "hook_type", "cta", "language", "vertical"]],
                         drop_first=True, dtype=float)
X = np.column_stack([np.ones(len(work)), work["log_spend"].values,
                     work["offer_shown"].astype(float).values, dummies.values])
names = ["intercept", "log_spend", "offer_shown"] + list(dummies.columns)
beta, *_ = np.linalg.lstsq(X, work["log_roas"].values, rcond=None)
resid = work["log_roas"].values - X @ beta
r2 = 1 - resid.var() / work["log_roas"].var()
reg = pd.DataFrame({"data_label": "SIMULATED", "term": names, "coefficient": np.round(beta, 4),
                    "approx_pct_effect_on_roas": np.round((np.exp(beta) - 1) * 100, 1)})
reg.to_csv(OUT / "attribute_regression.csv", index=False)

# Budget reallocation scenarios (same total spend unless stated).
total_spend, total_rev = df.spend_inr.sum(), df.attributed_revenue_inr.sum()
blended_roas = total_rev / total_spend
q75, q25 = df.roas.quantile(0.75), df.roas.quantile(0.25)
top = df[df.roas >= q75]; bottom = df[df.roas <= q25]
top_roas = top.attributed_revenue_inr.sum() / top.spend_inr.sum()
bottom_roas = bottom.attributed_revenue_inr.sum() / bottom.spend_inr.sum()
below1 = df[df.roas < 1.0]

scenarios = []
for share, decay, label in [(0.10, 0.85, "Shift 10% of bottom-quartile spend to top-quartile creatives"),
                            (0.20, 0.85, "Shift 20% of bottom-quartile spend to top-quartile creatives"),
                            (0.20, 0.70, "Shift 20% with stronger diminishing returns (70% marginal ROAS)")]:
    moved = bottom.spend_inr.sum() * share
    lost = moved * bottom_roas
    gained = moved * top_roas * decay
    new_rev = total_rev - lost + gained
    scenarios.append(dict(data_label="SIMULATED", scenario=label, spend_moved_inr=round(moved, 2),
                          revenue_lost_inr=round(lost, 2), revenue_gained_inr=round(gained, 2),
                          incremental_revenue_inr=round(gained - lost, 2),
                          new_blended_roas=round(new_rev / total_spend, 3),
                          roas_uplift_pct=round((new_rev / total_spend / blended_roas - 1) * 100, 2)))
# Pause ROAS < 1 creatives and redeploy their full spend at 85% of top-quartile ROAS.
moved = below1.spend_inr.sum()
gained = moved * top_roas * 0.85
new_rev = total_rev - below1.attributed_revenue_inr.sum() + gained
scenarios.append(dict(data_label="SIMULATED",
                      scenario="Pause ROAS below 1.0 creatives, redeploy spend to top-quartile pattern",
                      spend_moved_inr=round(moved, 2),
                      revenue_lost_inr=round(below1.attributed_revenue_inr.sum(), 2),
                      revenue_gained_inr=round(gained, 2),
                      incremental_revenue_inr=round(gained - below1.attributed_revenue_inr.sum(), 2),
                      new_blended_roas=round(new_rev / total_spend, 3),
                      roas_uplift_pct=round((new_rev / total_spend / blended_roas - 1) * 100, 2)))
scen = pd.DataFrame(scenarios)
scen.to_csv(OUT / "budget_reallocation_scenarios.csv", index=False)

def best(dim):
    a = attribute_perf[attribute_perf.attribute == dim].sort_values("roas", ascending=False)
    return a.iloc[0], a.iloc[-1]

fmt_b, fmt_w = best("creative_format"); cta_b, cta_w = best("cta")
hook_b, hook_w = best("hook_type"); lang_b, lang_w = best("language")
best_cell = matrix.iloc[0]; worst_cell = matrix.iloc[-1]
main_scen = scen.iloc[1]; pause_scen = scen.iloc[3]
ugc_coef = reg[reg.term == "creative_format_UGC-style video"].iloc[0]
whatsapp_coef = reg[reg.term == "cta_WhatsApp"].iloc[0] if "cta_WhatsApp" in set(reg.term) else None

summary = pd.DataFrame([
    ("data_label", "SIMULATED"), ("seed", SEED), ("advertisers", N_ADVERTISERS),
    ("creatives", len(df)), ("total_spend_inr", round(total_spend, 2)),
    ("total_attributed_revenue_inr", round(total_rev, 2)), ("blended_roas", round(blended_roas, 3)),
    ("top_quartile_roas_spend_weighted", round(top_roas, 3)),
    ("bottom_quartile_roas_spend_weighted", round(bottom_roas, 3)),
    ("creatives_roas_below_1", len(below1)),
    ("spend_on_roas_below_1_inr", round(below1.spend_inr.sum(), 2)),
    ("spend_share_roas_below_1_pct", round(below1.spend_inr.sum() / total_spend * 100, 2)),
    ("best_format", fmt_b.attribute_value), ("best_format_roas", fmt_b.roas),
    ("worst_format", fmt_w.attribute_value), ("worst_format_roas", fmt_w.roas),
    ("best_cta", cta_b.attribute_value), ("best_cta_roas", cta_b.roas),
    ("worst_cta", cta_w.attribute_value), ("worst_cta_roas", cta_w.roas),
    ("best_hook", hook_b.attribute_value), ("best_hook_roas", hook_b.roas),
    ("best_language", lang_b.attribute_value), ("best_language_roas", lang_b.roas),
    ("best_format_cta_cell", f"{best_cell.creative_format} + {best_cell.cta}"),
    ("best_format_cta_roas", best_cell.roas),
    ("regression_r2_log_roas", round(float(r2), 3)),
    ("shift20_incremental_revenue_inr", main_scen.incremental_revenue_inr),
    ("shift20_new_blended_roas", main_scen.new_blended_roas),
    ("shift20_roas_uplift_pct", main_scen.roas_uplift_pct),
    ("pause_below1_incremental_revenue_inr", pause_scen.incremental_revenue_inr),
    ("pause_below1_new_blended_roas", pause_scen.new_blended_roas),
    ("pause_below1_roas_uplift_pct", pause_scen.roas_uplift_pct),
], columns=["metric", "value"])
summary.to_csv(OUT / "summary.csv", index=False)

def inr(x): return f"INR {x:,.0f}"

findings = f"""# Findings: AI Creative Attribute and ROAS Budget Reallocation Analyser

All data in this project is SIMULATED with a fixed seed ({SEED}). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- {len(df):,} simulated creatives from {N_ADVERTISERS} SMB advertisers spent {inr(total_spend)} and returned {inr(total_rev)} in attributed revenue, a blended ROAS of {blended_roas:.2f}x.
- Spend-weighted ROAS is {top_roas:.2f}x in the top creative quartile against {bottom_roas:.2f}x in the bottom quartile, a {top_roas / bottom_roas:.1f}x gap inside the same simulated advertiser base. The problem is creative allocation, not total budget.
- {len(below1)} creatives ({len(below1) / len(df) * 100:.1f}% of creatives) sit below 1.0x ROAS and still absorb {inr(below1.spend_inr.sum())}, which is {below1.spend_inr.sum() / total_spend * 100:.1f}% of all spend.

## Finding 1: format and CTA carry the signal, not spend level

- {fmt_b.attribute_value} is the strongest format at {fmt_b.roas:.2f}x ROAS (CTR {fmt_b.ctr_pct:.2f}%, CPA {inr(fmt_b.cpa_inr)}), against {fmt_w.attribute_value} at {fmt_w.roas:.2f}x. {cta_b.attribute_value} is the strongest CTA at {cta_b.roas:.2f}x against {cta_w.attribute_value} at {cta_w.roas:.2f}x.
- The best format and CTA combination is {best_cell.creative_format} with a {best_cell.cta} CTA at {best_cell.roas:.2f}x ROAS on {inr(best_cell.spend_inr)} of spend; the weakest cell, {worst_cell.creative_format} with {worst_cell.cta}, returns {worst_cell.roas:.2f}x.
- {hook_b.attribute_value} hooks lead at {hook_b.roas:.2f}x and {lang_b.attribute_value} copy leads languages at {lang_b.roas:.2f}x against {lang_w.attribute_value} at {lang_w.roas:.2f}x, which fits SMB audiences who buy on a clear offer in the language they speak at home.
- A log-ROAS regression with format, hook, CTA, language and vertical dummies explains R-squared {r2:.2f} of creative-level variation. UGC-style video carries an approximate {ugc_coef.approx_pct_effect_on_roas:.0f}% ROAS effect against the carousel baseline after controlling for vertical and spend, so the format gap is not just vertical mix.

## Finding 2: reallocation beats asking SMBs for more budget

- Shifting 20% of bottom-quartile spend ({inr(main_scen.spend_moved_inr)}) into top-quartile creative patterns, assuming the moved budget earns only 85% of current top-quartile ROAS to allow for diminishing returns, adds {inr(main_scen.incremental_revenue_inr)} of attributed revenue at the same total spend and lifts blended ROAS from {blended_roas:.2f}x to {main_scen.new_blended_roas:.2f}x ({main_scen.roas_uplift_pct:.1f}% uplift).
- Even with stronger diminishing returns at 70% marginal ROAS, the same shift adds {inr(scen.iloc[2].incremental_revenue_inr)} and lifts ROAS by {scen.iloc[2].roas_uplift_pct:.1f}%.
- Pausing every sub-1.0x creative and redeploying that spend into the top-quartile pattern adds {inr(pause_scen.incremental_revenue_inr)} and takes blended ROAS to {pause_scen.new_blended_roas:.2f}x ({pause_scen.roas_uplift_pct:.1f}% uplift), before any new advertiser acquisition.

## Action recommended

- Make the winning pattern the default AI creative template for new SMB campaigns: UGC-style or demo video, offer-led hook, WhatsApp CTA, Hinglish copy, with static Learn More variants generated only as a deliberate test cell.
- Add a weekly creative kill rule: pause creatives below 1.0x ROAS after a minimum spend threshold, and auto-shift a fixed share of freed budget to the advertiser's own top creative before asking the SMB to raise budget.
- Report ROAS, CPA and CTR by creative attribute in the advertiser dashboard, not only by campaign, so the SMB sees why budget moved.

## Impact if the pattern held on real data

- Same-spend revenue gain of {inr(main_scen.incremental_revenue_inr)} in the 20% shift scenario and {inr(pause_scen.incremental_revenue_inr)} in the pause-and-redeploy scenario, with blended ROAS up {main_scen.roas_uplift_pct:.1f}% to {pause_scen.roas_uplift_pct:.1f}%. For an SMB platform, higher advertiser ROAS is also a retention lever, because advertisers who see return keep spending.

## Limitations and real fields that would replace assumptions

- Simulated attribute effects, CPMs, CTRs, conversion rates and order values are assumptions. Real fields needed: creative_id and attribute tags from the AI generator, platform impressions, clicks, spend and frequency by day, conversion events with attribution window, order or lead value from CRM or WhatsApp, advertiser vertical, city and budget cap.
- ROAS here is attributed revenue over spend with no incrementality test, no view-through split and no creative fatigue curve. On real data I would add days-since-launch fatigue, frequency caps and a holdout or geo split before claiming causal lift.
- The reallocation scenario assumes moved budget can earn 70% to 85% of top-quartile ROAS. Real marginal ROAS falls as audiences saturate, so the scenario is a planning bound, not a promise.

## Files

- simulated_creatives.csv: simulated creative-level panel (labelled SIMULATED).
- attribute_performance.csv: ROAS, CTR, CPC and CPA by format, hook, CTA, language, offer and vertical.
- format_cta_matrix.csv: spend-weighted ROAS for every format and CTA combination.
- attribute_regression.csv: log-ROAS dummy regression coefficients.
- budget_reallocation_scenarios.csv: same-spend reallocation scenarios.
- summary.csv: headline computed numbers.
"""
(OUT / "findings.md").write_text(findings)
print(summary.to_string(index=False))
print("\nScenarios:\n", scen.to_string(index=False))
print("\nAttribute performance:\n", attribute_perf.to_string(index=False))
