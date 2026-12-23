"""
SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker
SIMULATED DATA ONLY. Fixed seed. No real Zocket or advertiser data.
Question: does first-month ROAS predict whether an SMB advertiser keeps
spending and expands, and what is early intervention worth in retained spend?
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 20261224
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent
N = 1000
MONTHS = 12

verticals = ["Restaurant and Cafe", "Salon and Beauty", "Coaching and Education",
             "Retail and Fashion", "Clinic and Healthcare", "Home Services"]
signup_months = pd.period_range("2025-01", periods=12, freq="M").astype(str)

advertisers = []
for i in range(1, N + 1):
    vertical = rng.choice(verticals, p=[0.22, 0.18, 0.16, 0.18, 0.12, 0.14])
    guided = bool(rng.random() < 0.45)                 # guided onboarding vs self-serve
    first_spend = float(rng.lognormal(np.log(12000), 0.60))
    # First-month ROAS: guided setup and a creative refresh in month 1 help.
    refresh_m1 = bool(rng.random() < (0.55 if guided else 0.25))
    log_roas = rng.normal(np.log(1.55), 0.62) + (0.22 if guided else 0) + (0.18 if refresh_m1 else 0)
    first_roas = float(np.exp(log_roas))
    advertisers.append(dict(advertiser_id=f"SIM-ADV-{i:04d}", vertical=vertical,
                            signup_month=str(rng.choice(signup_months)),
                            onboarding="Guided setup" if guided else "Self-serve",
                            creative_refresh_month1=refresh_m1,
                            first_month_spend_inr=round(first_spend, 2),
                            first_month_roas=round(first_roas, 3)))
adv = pd.DataFrame(advertisers)

def roas_band(r):
    if r < 1: return "Below 1.0x"
    if r < 2: return "1.0x to 2.0x"
    if r < 3.5: return "2.0x to 3.5x"
    return "Above 3.5x"

adv["first_month_roas_band"] = adv.first_month_roas.map(roas_band)
band_order = ["Below 1.0x", "1.0x to 2.0x", "2.0x to 3.5x", "Above 3.5x"]

# Monthly panel: churn hazard and spend growth depend on first-month ROAS,
# onboarding and whether creatives are refreshed that month.
rows = []
for _, a in adv.iterrows():
    spend = a.first_month_spend_inr
    alive = True
    for age in range(MONTHS):
        if not alive:
            rows.append(dict(data_label="SIMULATED", advertiser_id=a.advertiser_id,
                             signup_month=a.signup_month, vertical=a.vertical,
                             onboarding=a.onboarding, first_month_roas_band=a.first_month_roas_band,
                             month_age=age, active=0, spend_inr=0.0, creative_refresh=False))
            continue
        refresh = bool(rng.random() < (0.50 if a.onboarding == "Guided setup" else 0.28))
        if age > 0:
            growth = {"Below 1.0x": -0.05, "1.0x to 2.0x": 0.005,
                      "2.0x to 3.5x": 0.035, "Above 3.5x": 0.05}[a.first_month_roas_band]
            growth += 0.02 if refresh else -0.015
            spend = max(spend * (1 + growth + rng.normal(0, 0.10)), 500)
        rows.append(dict(data_label="SIMULATED", advertiser_id=a.advertiser_id,
                         signup_month=a.signup_month, vertical=a.vertical,
                         onboarding=a.onboarding, first_month_roas_band=a.first_month_roas_band,
                         month_age=age, active=1, spend_inr=round(spend, 2),
                         creative_refresh=refresh))
        # Hazard of not returning next month; highest right after month 1 for weak ROAS.
        base = {"Below 1.0x": 0.20, "1.0x to 2.0x": 0.11,
                "2.0x to 3.5x": 0.055, "Above 3.5x": 0.030}[a.first_month_roas_band]
        if age == 0:
            base *= 1.45
        elif age <= 2:
            base *= 1.15
        else:
            base *= 0.75
        if a.onboarding == "Guided setup":
            base *= 0.72
        if refresh:
            base *= 0.80
        if rng.random() < base:
            alive = False

panel = pd.DataFrame(rows)
panel.to_csv(OUT / "simulated_advertiser_months.csv", index=False)
adv_out = adv.copy(); adv_out.insert(0, "data_label", "SIMULATED")
adv_out.to_csv(OUT / "simulated_advertisers.csv", index=False)

# Retention and spend expansion by first-month ROAS band.
band_rows = []
for band in band_order:
    ids = adv[adv.first_month_roas_band == band].advertiser_id
    p = panel[panel.advertiser_id.isin(ids)]
    n = len(ids)
    def ret(age): return p[p.month_age == age].active.mean() * 100
    m1 = p[p.month_age == 0].spend_inr.mean()
    surv6 = p[(p.month_age == 6) & (p.active == 1)].spend_inr.mean()
    cum = p.groupby("advertiser_id").spend_inr.sum().mean()
    band_rows.append(dict(data_label="SIMULATED", first_month_roas_band=band, advertisers=n,
                          share_of_advertisers_pct=round(n / N * 100, 1),
                          avg_first_month_spend_inr=round(m1, 2),
                          retention_month3_pct=round(ret(3), 1),
                          retention_month6_pct=round(ret(6), 1),
                          retention_month12_pct=round(ret(11), 1),
                          avg_month7_spend_survivors_inr=round(surv6, 2),
                          spend_expansion_index_month7=round(surv6 / m1, 3),
                          avg_12m_cumulative_spend_inr=round(cum, 2),
                          total_12m_spend_inr=round(p.spend_inr.sum(), 2)))
bands = pd.DataFrame(band_rows)
bands.to_csv(OUT / "roas_band_retention_expansion.csv", index=False)

# Signup-month cohort view (ad-specific: spend retained, not just logos).
cohort = panel.pivot_table(index="signup_month", columns="month_age", values="active",
                           aggfunc="mean").round(3) * 100
cohort.columns = [f"retention_age_{c}_pct" for c in cohort.columns]
cohort.insert(0, "data_label", "SIMULATED")
cohort.reset_index().to_csv(OUT / "signup_cohort_retention.csv", index=False)

# Onboarding and creative refresh cuts.
def cut(col):
    out = []
    for val, ids in adv.groupby(col).advertiser_id:
        p = panel[panel.advertiser_id.isin(ids)]
        out.append(dict(data_label="SIMULATED", segment=f"{col} = {val}", advertisers=len(ids),
                        avg_first_month_roas=round(adv[adv.advertiser_id.isin(ids)].first_month_roas.mean(), 2),
                        retention_month3_pct=round(p[p.month_age == 3].active.mean() * 100, 1),
                        retention_month6_pct=round(p[p.month_age == 6].active.mean() * 100, 1),
                        retention_month12_pct=round(p[p.month_age == 11].active.mean() * 100, 1),
                        avg_12m_cumulative_spend_inr=round(p.groupby("advertiser_id").spend_inr.sum().mean(), 2)))
    return out

segments = pd.DataFrame(cut("onboarding") + cut("creative_refresh_month1") + cut("vertical"))
segments.to_csv(OUT / "onboarding_refresh_vertical_segments.csv", index=False)

# Churn timing: share of all churn events by age and band.
panel_sorted = panel.sort_values(["advertiser_id", "month_age"])
last_active = panel_sorted[panel_sorted.active == 1].groupby("advertiser_id").month_age.max()
churned = last_active[last_active < 11]
churn_timing = (churned.value_counts().sort_index().rename_axis("last_active_month_age")
                .reset_index(name="advertisers_churned_after_this_month"))
churn_timing["share_of_all_churn_pct"] = (churn_timing.advertisers_churned_after_this_month
                                          / len(churned) * 100).round(1)
churn_timing.insert(0, "data_label", "SIMULATED")
churn_timing.to_csv(OUT / "churn_timing.csv", index=False)
early_churn_share = churned[churned <= 2].shape[0] / len(churned) * 100

# Scenario: guided onboarding + month-1 creative refresh for the two weakest
# ROAS bands. Assumption stated plainly: intervention closes half the gap
# between each weak band's month-6 retention and the next band up, and saved
# advertisers spend at their band's average cumulative spend from month 4 on.
weak = bands.iloc[0]; mid = bands.iloc[1]; strong = bands.iloc[2]; top = bands.iloc[3]
scen_rows = []
total_saved_advertisers = 0.0; total_retained_spend = 0.0
for weak_band, next_band in [(weak, mid), (mid, strong)]:
    gap_pp = next_band.retention_month6_pct - weak_band.retention_month6_pct
    saved = weak_band.advertisers * (gap_pp / 2) / 100
    # Retained spend per saved advertiser: average spend in months 4 to 12
    # among that band's advertisers who were still active at month 6.
    ids = adv[adv.first_month_roas_band == weak_band.first_month_roas_band].advertiser_id
    p = panel[panel.advertiser_id.isin(ids)]
    alive6 = p[(p.month_age == 6) & (p.active == 1)].advertiser_id
    spend_m4_12 = p[p.advertiser_id.isin(alive6) & (p.month_age >= 3)].groupby("advertiser_id").spend_inr.sum().mean()
    retained = saved * spend_m4_12
    total_saved_advertisers += saved; total_retained_spend += retained
    scen_rows.append(dict(data_label="SIMULATED", band=weak_band.first_month_roas_band,
                          advertisers=weak_band.advertisers,
                          current_month6_retention_pct=weak_band.retention_month6_pct,
                          next_band_month6_retention_pct=next_band.retention_month6_pct,
                          assumed_retention_lift_pp=round(gap_pp / 2, 1),
                          extra_advertisers_retained_at_month6=round(saved, 1),
                          avg_spend_months4_12_per_saved_advertiser_inr=round(spend_m4_12, 2),
                          retained_spend_inr=round(retained, 2)))
scen = pd.DataFrame(scen_rows)
scen.to_csv(OUT / "early_intervention_scenario.csv", index=False)

total_spend_12m = panel.spend_inr.sum()
guided_row = segments[segments.segment == "onboarding = Guided setup"].iloc[0]
self_row = segments[segments.segment == "onboarding = Self-serve"].iloc[0]
refresh_row = segments[segments.segment == "creative_refresh_month1 = True"].iloc[0]
norefresh_row = segments[segments.segment == "creative_refresh_month1 = False"].iloc[0]

summary = pd.DataFrame([
    ("data_label", "SIMULATED"), ("seed", SEED), ("advertisers", N),
    ("total_12m_managed_spend_inr", round(total_spend_12m, 2)),
    ("weak_band_advertisers", int(weak.advertisers)),
    ("weak_band_retention_month6_pct", weak.retention_month6_pct),
    ("top_band_retention_month6_pct", top.retention_month6_pct),
    ("weak_band_retention_month12_pct", weak.retention_month12_pct),
    ("top_band_retention_month12_pct", top.retention_month12_pct),
    ("weak_band_avg_12m_spend_inr", weak.avg_12m_cumulative_spend_inr),
    ("top_band_avg_12m_spend_inr", top.avg_12m_cumulative_spend_inr),
    ("top_to_weak_12m_spend_multiple", round(top.avg_12m_cumulative_spend_inr / weak.avg_12m_cumulative_spend_inr, 2)),
    ("top_band_spend_expansion_index_month7", top.spend_expansion_index_month7),
    ("weak_band_spend_expansion_index_month7", weak.spend_expansion_index_month7),
    ("guided_retention_month6_pct", guided_row.retention_month6_pct),
    ("selfserve_retention_month6_pct", self_row.retention_month6_pct),
    ("refresh_month1_retention_month6_pct", refresh_row.retention_month6_pct),
    ("no_refresh_month1_retention_month6_pct", norefresh_row.retention_month6_pct),
    ("churned_advertisers", len(churned)),
    ("share_of_churn_by_month3_pct", round(early_churn_share, 1)),
    ("scenario_extra_advertisers_retained", round(total_saved_advertisers, 1)),
    ("scenario_retained_spend_inr", round(total_retained_spend, 2)),
    ("scenario_retained_spend_share_of_12m_pct", round(total_retained_spend / total_spend_12m * 100, 2)),
], columns=["metric", "value"])
summary.to_csv(OUT / "summary.csv", index=False)

def inr(x): return f"INR {x:,.0f}"

findings = f"""# Findings: SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker

All data in this project is SIMULATED with a fixed seed ({SEED}). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- {N:,} simulated SMB advertisers are tracked for 12 months from signup, managing {inr(total_spend_12m)} of simulated ad spend in total.
- First-month ROAS splits retention brutally: advertisers below 1.0x ROAS in month 1 retain at {weak.retention_month6_pct:.1f}% by month 6 and {weak.retention_month12_pct:.1f}% by month 12, against {top.retention_month6_pct:.1f}% and {top.retention_month12_pct:.1f}% for advertisers above 3.5x.
- The same split drives spend value: an above-3.5x advertiser spends {inr(top.avg_12m_cumulative_spend_inr)} over 12 months on average, {top.avg_12m_cumulative_spend_inr / weak.avg_12m_cumulative_spend_inr:.1f}x the {inr(weak.avg_12m_cumulative_spend_inr)} of a below-1.0x advertiser, because survivors also expand budgets (month 7 spend index {top.spend_expansion_index_month7:.2f} against month 1, versus {weak.spend_expansion_index_month7:.2f} for the weak band).

## Finding 1: month 1 ROAS is an early-warning score, and churn is front-loaded

- Retention rises monotonically across the four first-month ROAS bands at months 3, 6 and 12 (see roas_band_retention_expansion.csv), so a single month-1 ROAS read is enough to triage which new SMBs need help first.
- {len(churned)} of {N:,} simulated advertisers churn inside 12 months, and {early_churn_share:.1f}% of that churn happens by the end of month 3. A save play that starts in month 4 is talking to a base that has already left.
- The weak band is not small: {int(weak.advertisers)} advertisers ({weak.share_of_advertisers_pct:.1f}% of signups) start below 1.0x ROAS, and the 1.0x to 2.0x band adds {int(mid.advertisers)} more, so a large share of intake needs intervention, not a small exception list.

## Finding 2: guided onboarding and an early creative refresh are the levers

- Guided-setup advertisers retain at {guided_row.retention_month6_pct:.1f}% at month 6 against {self_row.retention_month6_pct:.1f}% for self-serve, and start with higher first-month ROAS ({guided_row.avg_first_month_roas:.2f}x against {self_row.avg_first_month_roas:.2f}x on average).
- Advertisers whose creative was refreshed in month 1 retain at {refresh_row.retention_month6_pct:.1f}% at month 6 against {norefresh_row.retention_month6_pct:.1f}% without a refresh. Fresh AI creative is cheap to generate; losing the advertiser is not.
- These are associations in simulated data, not causal proof. On real data I would check whether guided advertisers were simply bigger or more serious at signup before crediting onboarding alone.

## Action recommended

- Score every new SMB at day 30 on first-month ROAS band. Below 2.0x triggers a named save play inside week 5: guided review call, fresh creative set in the winning format, budget shifted to the best creative, and a WhatsApp CTA check.
- Make a month-1 creative refresh automatic for every advertiser below 2.0x ROAS instead of waiting for the SMB to ask.
- Report retention and spend expansion by first-month ROAS band in the monthly business review, so product and growth see retained spend, not only new signups.

## Impact scenario (simulated, assumption stated)

- If guided onboarding plus a month-1 creative refresh closed only half the month-6 retention gap between each weak band and the next band up, about {total_saved_advertisers:.0f} extra advertisers would still be active at month 6 and retained spend over months 4 to 12 would be {inr(total_retained_spend)}, equal to {total_retained_spend / total_spend_12m * 100:.1f}% of total simulated 12-month managed spend, with no extra acquisition cost.
- The scenario values saved advertisers at their own band's survivor spend, not at top-band spend, so it does not assume weak advertisers suddenly behave like strong ones.

## Limitations and real fields that would replace assumptions

- Simulated ROAS bands, churn hazards, spend growth and onboarding effects are assumptions. Real fields needed: advertiser signup date, onboarding type and completion, daily spend by campaign, attributed revenue or lead value for ROAS, creative refresh timestamps, plan and billing status, failed payments, vertical and city.
- Churn here means no spend in later months. Real data must separate paused advertisers, seasonal SMBs and failed-payment churn, because each needs a different save play.
- First-month ROAS on real data is noisy for low-spend SMBs, so I would add a minimum spend threshold and a week-2 leading indicator (CTR and cost per lead) before labelling an advertiser weak.

## Files

- simulated_advertisers.csv and simulated_advertiser_months.csv: simulated advertiser panel (labelled SIMULATED).
- roas_band_retention_expansion.csv: retention at months 3, 6 and 12 and spend expansion by first-month ROAS band.
- signup_cohort_retention.csv: retention by signup month and age.
- onboarding_refresh_vertical_segments.csv: onboarding, refresh and vertical cuts.
- churn_timing.csv: when churn happens.
- early_intervention_scenario.csv: retained-spend scenario with assumptions.
- summary.csv: headline computed numbers.
"""
(OUT / "findings.md").write_text(findings)
print(summary.to_string(index=False))
print("\nBands:\n", bands.to_string(index=False))
print("\nSegments:\n", segments.to_string(index=False))
print("\nScenario:\n", scen.to_string(index=False))
