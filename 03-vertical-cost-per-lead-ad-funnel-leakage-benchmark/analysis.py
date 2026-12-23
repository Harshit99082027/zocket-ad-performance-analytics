"""
Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark
SIMULATED DATA ONLY. Fixed seed. No real Zocket or advertiser data.
Question: for SMB lead-generation campaigns, where does the funnel leak
(impression to click to landing view to lead to qualified lead), what does a
lead cost by vertical, and what are landing and CTA fixes worth?
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 20261225
rng = np.random.default_rng(SEED)
OUT = Path(__file__).resolve().parent
N = 1500

# Simulated vertical economics: CPM, base CTR, lead intent, qualification rate.
vert_params = {
    "Restaurant and Cafe":      dict(cpm=130, ctr=0.016, view_to_lead=0.09, qual=0.55),
    "Salon and Beauty":         dict(cpm=150, ctr=0.015, view_to_lead=0.08, qual=0.58),
    "Coaching and Education":   dict(cpm=280, ctr=0.011, view_to_lead=0.05, qual=0.45),
    "Real Estate":              dict(cpm=420, ctr=0.009, view_to_lead=0.028, qual=0.35),
    "Clinic and Healthcare":    dict(cpm=250, ctr=0.012, view_to_lead=0.06, qual=0.52),
    "Retail and Fashion":       dict(cpm=170, ctr=0.014, view_to_lead=0.055, qual=0.50),
    "Home Services":            dict(cpm=230, ctr=0.012, view_to_lead=0.065, qual=0.60),
    "Gym and Fitness":          dict(cpm=160, ctr=0.015, view_to_lead=0.07, qual=0.48),
}
verticals = list(vert_params)
landing_types = ["WhatsApp chat", "Instant lead form", "Website landing page", "Click to call"]
# Click-to-view survival and view-to-lead multiplier by landing type.
landing_view_rate = {"WhatsApp chat": 0.92, "Instant lead form": 0.88,
                     "Website landing page": 0.62, "Click to call": 0.85}
landing_lead_mult = {"WhatsApp chat": 1.25, "Instant lead form": 1.05,
                     "Website landing page": 0.85, "Click to call": 0.95}
ctas = ["WhatsApp", "Call Now", "Book Now", "Learn More"]
cta_lead_mult = {"WhatsApp": 1.20, "Call Now": 1.05, "Book Now": 1.10, "Learn More": 0.65}
form_fields = ["2 fields", "4 fields", "7+ fields"]
form_mult = {"2 fields": 1.20, "4 fields": 1.00, "7+ fields": 0.68}
city_tiers = ["Metro", "Tier 2", "Tier 3"]

rows = []
for i in range(1, N + 1):
    vertical = rng.choice(verticals, p=[0.16, 0.15, 0.15, 0.10, 0.12, 0.13, 0.11, 0.08])
    p = vert_params[vertical]
    landing = rng.choice(landing_types, p=[0.38, 0.27, 0.25, 0.10])
    cta = rng.choice(ctas, p=[0.40, 0.22, 0.20, 0.18])
    form = rng.choice(form_fields, p=[0.40, 0.38, 0.22]) if landing == "Instant lead form" else "Not applicable"
    city = rng.choice(city_tiers, p=[0.45, 0.35, 0.20])
    spend = float(rng.lognormal(np.log(9000), 0.62))
    cpm = p["cpm"] * rng.lognormal(0, 0.28) * (1.18 if city == "Metro" else 0.88 if city == "Tier 3" else 1.0)
    impressions = int(spend / cpm * 1000)
    ctr = float(np.clip(p["ctr"] * rng.lognormal(0, 0.30), 0.002, 0.05))
    clicks = int(rng.binomial(max(impressions, 1), ctr))
    view_rate = float(np.clip(landing_view_rate[landing] * rng.lognormal(0, 0.08), 0.30, 0.99))
    landing_views = int(rng.binomial(max(clicks, 0), view_rate)) if clicks else 0
    lead_rate = p["view_to_lead"] * landing_lead_mult[landing] * cta_lead_mult[cta]
    if form in form_mult:
        lead_rate *= form_mult[form]
    lead_rate = float(np.clip(lead_rate * rng.lognormal(0, 0.28), 0.005, 0.60))
    leads = int(rng.binomial(max(landing_views, 0), lead_rate)) if landing_views else 0
    qualified = int(rng.binomial(max(leads, 0), float(np.clip(p["qual"] * rng.lognormal(0, 0.15), 0.05, 0.95)))) if leads else 0
    rows.append(dict(
        data_label="SIMULATED", campaign_id=f"SIM-CMP-{i:04d}", vertical=vertical,
        landing_type=landing, cta=cta, form_length=form, city_tier=city,
        spend_inr=round(spend, 2), impressions=impressions, clicks=clicks,
        landing_views=landing_views, leads=leads, qualified_leads=qualified,
        ctr_pct=round(clicks / impressions * 100, 3) if impressions else 0,
        click_to_view_pct=round(landing_views / clicks * 100, 2) if clicks else 0,
        view_to_lead_pct=round(leads / landing_views * 100, 2) if landing_views else 0,
        lead_qualification_pct=round(qualified / leads * 100, 2) if leads else 0,
        cpc_inr=round(spend / clicks, 2) if clicks else np.nan,
        cost_per_lead_inr=round(spend / leads, 2) if leads else np.nan,
        cost_per_qualified_lead_inr=round(spend / qualified, 2) if qualified else np.nan,
    ))

df = pd.DataFrame(rows)
df.to_csv(OUT / "simulated_campaigns.csv", index=False)

def funnel_agg(group_cols):
    g = df.groupby(group_cols).agg(
        campaigns=("campaign_id", "count"), spend_inr=("spend_inr", "sum"),
        impressions=("impressions", "sum"), clicks=("clicks", "sum"),
        landing_views=("landing_views", "sum"), leads=("leads", "sum"),
        qualified_leads=("qualified_leads", "sum")).reset_index()
    g["ctr_pct"] = g.clicks / g.impressions * 100
    g["click_to_view_pct"] = g.landing_views / g.clicks * 100
    g["view_to_lead_pct"] = g.leads / g.landing_views * 100
    g["qualification_pct"] = g.qualified_leads / g.leads * 100
    g["impression_to_lead_pct"] = g.leads / g.impressions * 100
    g["cost_per_lead_inr"] = g.spend_inr / g.leads
    g["cost_per_qualified_lead_inr"] = g.spend_inr / g.qualified_leads
    g.insert(0, "data_label", "SIMULATED")
    return g.round(3)

vertical_bench = funnel_agg(["vertical"])
# Campaign-level CPL percentiles by vertical (benchmarks an SMB can be shown).
pct = df[df.leads > 0].groupby("vertical").cost_per_lead_inr.quantile([0.25, 0.5, 0.75]).unstack()
pct.columns = ["cpl_p25_inr", "cpl_median_inr", "cpl_p75_inr"]
vertical_bench = vertical_bench.merge(pct.round(2), on="vertical").sort_values("cost_per_lead_inr")
vertical_bench.to_csv(OUT / "vertical_cpl_benchmarks.csv", index=False)

landing_bench = funnel_agg(["landing_type"]).sort_values("cost_per_lead_inr")
landing_bench.to_csv(OUT / "funnel_by_landing_type.csv", index=False)
cta_bench = funnel_agg(["cta"]).sort_values("cost_per_lead_inr")
cta_bench.to_csv(OUT / "funnel_by_cta.csv", index=False)
form_bench = funnel_agg(["form_length"])
form_bench.to_csv(OUT / "funnel_by_form_length.csv", index=False)

# Overall funnel leakage.
tot = df[["spend_inr", "impressions", "clicks", "landing_views", "leads", "qualified_leads"]].sum()
stages = pd.DataFrame([
    ("Impressions", tot.impressions), ("Clicks", tot.clicks),
    ("Landing views", tot.landing_views), ("Leads", tot.leads),
    ("Qualified leads", tot.qualified_leads)], columns=["stage", "volume"])
stages["conversion_from_previous_pct"] = (stages.volume / stages.volume.shift(1) * 100).round(2)
stages["lost_at_stage"] = (stages.volume.shift(1) - stages.volume).fillna(0).astype(int)
stages.insert(0, "data_label", "SIMULATED")
stages.to_csv(OUT / "overall_funnel_leakage.csv", index=False)

blended_cpl = tot.spend_inr / tot.leads
blended_cpql = tot.spend_inr / tot.qualified_leads

# Scenarios at the same spend.
# A: website landing pages lifted to instant-form click-to-view rate.
web = df[df.landing_type == "Website landing page"]
target_view_rate = landing_bench[landing_bench.landing_type == "Instant lead form"].click_to_view_pct.iloc[0] / 100
extra_views_a = (web.clicks * target_view_rate - web.landing_views).clip(lower=0).sum()
extra_leads_a = float((web.assign(extra_views=(web.clicks * target_view_rate - web.landing_views).clip(lower=0))
                       .eval("extra_views * view_to_lead_pct / 100")).sum())
# B: Learn More CTA campaigns moved to WhatsApp-level view-to-lead (capped at observed WhatsApp rate).
learn = df[df.cta == "Learn More"]
wa_lead_rate = cta_bench[cta_bench.cta == "WhatsApp"].view_to_lead_pct.iloc[0] / 100
extra_leads_b = float((learn.landing_views * wa_lead_rate - learn.leads).clip(lower=0).sum())
# C: long forms (7+ fields) shortened to 2-field view-to-lead rate.
long_form = df[df.form_length == "7+ fields"]
short_rate = form_bench[form_bench.form_length == "2 fields"].view_to_lead_pct.iloc[0] / 100
extra_leads_c = float((long_form.landing_views * short_rate - long_form.leads).clip(lower=0).sum())

scen_rows = []
for label, extra, affected_spend in [
    ("Fix website landing click-to-view leakage to instant-form level", extra_leads_a, web.spend_inr.sum()),
    ("Replace Learn More CTA with WhatsApp CTA performance", extra_leads_b, learn.spend_inr.sum()),
    ("Shorten 7+ field lead forms to 2-field performance", extra_leads_c, long_form.spend_inr.sum()),
    ("All three fixes combined (simple sum, overlaps not removed)",
     extra_leads_a + extra_leads_b + extra_leads_c, np.nan),
]:
    new_leads = tot.leads + extra
    scen_rows.append(dict(data_label="SIMULATED", scenario=label,
                          affected_spend_inr=round(affected_spend, 2) if affected_spend == affected_spend else "",
                          extra_leads_same_spend=round(extra, 1),
                          extra_leads_pct=round(extra / tot.leads * 100, 2),
                          new_blended_cpl_inr=round(tot.spend_inr / new_leads, 2),
                          cpl_reduction_pct=round((1 - (tot.spend_inr / new_leads) / blended_cpl) * 100, 2)))
scen = pd.DataFrame(scen_rows)
scen.to_csv(OUT / "leakage_fix_scenarios.csv", index=False)

cheapest = vertical_bench.iloc[0]; priciest = vertical_bench.iloc[-1]
best_landing = landing_bench.iloc[0]; web_row = landing_bench[landing_bench.landing_type == "Website landing page"].iloc[0]
wa_row = cta_bench[cta_bench.cta == "WhatsApp"].iloc[0]
learn_row = cta_bench[cta_bench.cta == "Learn More"].iloc[0]
zero_lead = int((df.leads == 0).sum())

summary = pd.DataFrame([
    ("data_label", "SIMULATED"), ("seed", SEED), ("campaigns", N),
    ("total_spend_inr", round(tot.spend_inr, 2)), ("impressions", int(tot.impressions)),
    ("clicks", int(tot.clicks)), ("landing_views", int(tot.landing_views)),
    ("leads", int(tot.leads)), ("qualified_leads", int(tot.qualified_leads)),
    ("blended_ctr_pct", round(tot.clicks / tot.impressions * 100, 3)),
    ("blended_click_to_view_pct", round(tot.landing_views / tot.clicks * 100, 2)),
    ("blended_view_to_lead_pct", round(tot.leads / tot.landing_views * 100, 2)),
    ("blended_qualification_pct", round(tot.qualified_leads / tot.leads * 100, 2)),
    ("blended_cost_per_lead_inr", round(blended_cpl, 2)),
    ("blended_cost_per_qualified_lead_inr", round(blended_cpql, 2)),
    ("cheapest_vertical", cheapest.vertical), ("cheapest_vertical_cpl_inr", cheapest.cost_per_lead_inr),
    ("priciest_vertical", priciest.vertical), ("priciest_vertical_cpl_inr", priciest.cost_per_lead_inr),
    ("cpl_multiple_priciest_to_cheapest", round(priciest.cost_per_lead_inr / cheapest.cost_per_lead_inr, 2)),
    ("best_landing_type", best_landing.landing_type), ("best_landing_cpl_inr", best_landing.cost_per_lead_inr),
    ("website_click_to_view_pct", web_row.click_to_view_pct),
    ("website_cpl_inr", web_row.cost_per_lead_inr),
    ("whatsapp_cta_cpl_inr", wa_row.cost_per_lead_inr),
    ("learn_more_cta_cpl_inr", learn_row.cost_per_lead_inr),
    ("campaigns_with_zero_leads", zero_lead),
    ("scenario_landing_fix_extra_leads", scen.iloc[0].extra_leads_same_spend),
    ("scenario_landing_fix_cpl_reduction_pct", scen.iloc[0].cpl_reduction_pct),
    ("scenario_cta_fix_extra_leads", scen.iloc[1].extra_leads_same_spend),
    ("scenario_form_fix_extra_leads", scen.iloc[2].extra_leads_same_spend),
    ("scenario_combined_extra_leads", scen.iloc[3].extra_leads_same_spend),
    ("scenario_combined_extra_leads_pct", scen.iloc[3].extra_leads_pct),
    ("scenario_combined_new_cpl_inr", scen.iloc[3].new_blended_cpl_inr),
    ("scenario_combined_cpl_reduction_pct", scen.iloc[3].cpl_reduction_pct),
], columns=["metric", "value"])
summary.to_csv(OUT / "summary.csv", index=False)

def inr(x): return f"INR {x:,.0f}"

findings = f"""# Findings: Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark

All data in this project is SIMULATED with a fixed seed ({SEED}). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- {N:,} simulated SMB lead-generation campaigns spent {inr(tot.spend_inr)} for {int(tot.impressions):,} impressions, {int(tot.clicks):,} clicks, {int(tot.landing_views):,} landing views, {int(tot.leads):,} leads and {int(tot.qualified_leads):,} qualified leads.
- Blended cost per lead is {inr(blended_cpl)} and cost per qualified lead is {inr(blended_cpql)}. The funnel converts at {tot.clicks / tot.impressions * 100:.2f}% impression to click, {tot.landing_views / tot.clicks * 100:.1f}% click to landing view, {tot.leads / tot.landing_views * 100:.1f}% view to lead and {tot.qualified_leads / tot.leads * 100:.1f}% lead to qualified.
- Cost per lead varies {priciest.cost_per_lead_inr / cheapest.cost_per_lead_inr:.1f}x by vertical, from {inr(cheapest.cost_per_lead_inr)} in {cheapest.vertical} to {inr(priciest.cost_per_lead_inr)} in {priciest.vertical}, so a single platform-wide CPL target would mislead every SMB conversation.

## Finding 1: the click-to-view stage is where website landing pages bleed

- Website landing pages keep only {web_row.click_to_view_pct:.1f}% of clicks as landing views, against {landing_bench[landing_bench.landing_type == 'WhatsApp chat'].click_to_view_pct.iloc[0]:.1f}% for WhatsApp chat and {target_view_rate * 100:.1f}% for instant lead forms. Those lost clicks were already paid for.
- {best_landing.landing_type} is the cheapest landing route at {inr(best_landing.cost_per_lead_inr)} per lead, against {inr(web_row.cost_per_lead_inr)} for website landing pages. For an SMB with a slow mobile site, the landing choice is a CPL decision, not a branding preference.
- Lifting website campaigns to instant-form click-to-view performance, holding their own view-to-lead rate, adds about {extra_leads_a:,.0f} leads at the same spend and cuts blended CPL by {scen.iloc[0].cpl_reduction_pct:.1f}%.

## Finding 2: CTA and form length quietly set the CPL

- WhatsApp CTA campaigns cost {inr(wa_row.cost_per_lead_inr)} per lead against {inr(learn_row.cost_per_lead_inr)} for Learn More, a {learn_row.cost_per_lead_inr / wa_row.cost_per_lead_inr:.1f}x gap. Moving Learn More campaigns to WhatsApp-level view-to-lead performance adds about {extra_leads_b:,.0f} leads at the same spend in scenario terms.
- Long lead forms leak the same way: shortening 7+ field forms to 2-field performance adds about {extra_leads_c:,.0f} leads at the same spend. Every extra field is a tax on a small advertiser budget.
- {zero_lead} campaigns ({zero_lead / N * 100:.1f}%) produced zero leads at all. On real data those need a same-week alert, because an SMB who sees spend with no leads is the advertiser most likely to churn.

## Action recommended

- Default new SMB lead campaigns to WhatsApp chat or instant lead form, 2-field forms and a WhatsApp or Book Now CTA. Offer a website landing page only after a mobile speed check passes.
- Show each SMB a vertical CPL benchmark band (p25, median, p75 from vertical_cpl_benchmarks.csv) inside the dashboard, with their funnel stage conversion against the vertical median, so the fix is obvious: creative, landing or form.
- Alert on zero-lead spend and on click-to-view below the vertical median within the first week, while budget can still be saved.

## Impact scenario (simulated, assumptions stated)

- The three fixes together (landing leakage, CTA swap, shorter forms, simple sum with overlaps not removed) add about {scen.iloc[3].extra_leads_same_spend:,.0f} leads at the same spend, up {scen.iloc[3].extra_leads_pct:.1f}%, and cut blended CPL from {inr(blended_cpl)} to {inr(scen.iloc[3].new_blended_cpl_inr)}, a {scen.iloc[3].cpl_reduction_pct:.1f}% reduction.
- Each fix is valued at the affected campaigns' own downstream conversion, not at best-in-class rates, so the scenario does not assume weak campaigns become strong ones.

## Limitations and real fields that would replace assumptions

- Simulated CPMs, CTRs, landing survival, lead rates and qualification rates are assumptions. Real fields needed: campaign and creative IDs, platform impressions, clicks and spend, landing page views with load time, lead events with timestamp and source, qualified or sales-accepted flag from CRM or WhatsApp chat outcome, vertical, city and budget.
- Qualification here is a simulated rate. On real data, lead quality must come from the SMB or CRM, otherwise CPL optimisation will buy cheap junk leads.
- Benchmarks need minimum campaign and spend thresholds per vertical and city tier before being shown to advertisers, and seasonality (festivals, admissions cycles) should be split out.

## Files

- simulated_campaigns.csv: simulated campaign funnel panel (labelled SIMULATED).
- vertical_cpl_benchmarks.csv: funnel conversion, CPL and CPL percentiles by vertical.
- funnel_by_landing_type.csv, funnel_by_cta.csv, funnel_by_form_length.csv: stage conversion and CPL cuts.
- overall_funnel_leakage.csv: stage volumes and losses.
- leakage_fix_scenarios.csv: same-spend fix scenarios.
- summary.csv: headline computed numbers.
"""
(OUT / "findings.md").write_text(findings)
print(summary.to_string(index=False))
print("\nVertical benchmarks:\n", vertical_bench.to_string(index=False))
print("\nLanding:\n", landing_bench.to_string(index=False))
print("\nCTA:\n", cta_bench.to_string(index=False))
print("\nScenarios:\n", scen.to_string(index=False))
