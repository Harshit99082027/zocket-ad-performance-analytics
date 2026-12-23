# Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (20261225) in `analysis.py`. It is not Zocket data, not any real advertiser data, and no campaign in it exists. Every CSV carries a `data_label` column set to SIMULATED. The point is to show how a data analyst would benchmark cost per lead by vertical and find where SMB lead-generation funnels leak for an AI ad platform.

## Question

For SMB lead-generation campaigns, where does the funnel leak from impression to click to landing view to lead to qualified lead, what does a lead cost by vertical, and what are landing-page, CTA and form-length fixes worth at the same spend?

## Data (simulated)

1,500 simulated lead-generation campaigns across eight verticals (restaurant and cafe, salon and beauty, coaching and education, real estate, clinic and healthcare, retail and fashion, home services, gym and fitness), four landing types (WhatsApp chat, instant lead form, website landing page, click to call), four CTAs, form lengths and city tiers. Total simulated spend is INR 15,858,313 for 81,697,467 impressions, 1,183,478 clicks, 978,036 landing views, 80,740 leads and 43,481 qualified leads.

## Method

- Stage conversion (CTR, click-to-view, view-to-lead, qualification), cost per lead and cost per qualified lead by vertical, landing type, CTA and form length, all spend-weighted from summed volumes.
- Campaign-level cost-per-lead percentiles (p25, median, p75) by vertical, because a benchmark band is what an SMB can actually be shown in a dashboard.
- Same-spend leakage-fix scenarios: website landing pages lifted to instant-form click-to-view performance, Learn More CTA campaigns moved to WhatsApp-level view-to-lead performance, and 7+ field forms shortened to 2-field performance, each valued at the affected campaigns' own downstream conversion.

Run it with `python3 analysis.py`. It uses pandas and numpy, the seed is fixed, and it rewrites every CSV plus `findings.md` in this folder.

## Finding

Blended cost per lead is INR 196 and cost per qualified lead is INR 365, but cost per lead varies 17.9x by vertical, from INR 96 in restaurant and cafe to INR 1,717 in real estate, so one platform-wide CPL target would mislead every SMB conversation. The click-to-view stage is where website landing pages bleed: they keep only 62.2% of clicks as landing views against 91.9% for WhatsApp chat, and cost INR 356 per lead against INR 150 for WhatsApp chat. CTA choice is just as decisive: WhatsApp CTA campaigns cost INR 166 per lead against INR 348 for Learn More. Long forms leak too, at INR 259 per lead for 7+ fields against INR 163 for 2 fields. Sixteen campaigns produced zero leads at all, which on real data needs a same-week alert because spend with no leads is the fastest route to churn.

## Action recommended

Default new SMB lead campaigns to WhatsApp chat or instant lead form, 2-field forms and a WhatsApp or Book Now CTA, and offer a website landing page only after a mobile speed check passes. Show each SMB its vertical CPL benchmark band and its own stage conversion against the vertical median inside the dashboard, so the fix is obvious: creative, landing or form. Alert on zero-lead spend and on click-to-view below the vertical median within the first week, while budget can still be saved.

## Impact (simulated scenario)

The three fixes together (landing leakage, CTA swap, shorter forms, simple sum with overlaps not removed) add about 15,155 leads at the same spend, up 18.8%, and cut blended cost per lead from INR 196 to INR 165, a 15.8% reduction. Individually, the landing fix adds about 4,491 leads, the CTA fix about 7,897 and the form fix about 2,768.

## Limitations and real fields that would replace assumptions

Simulated CPMs, CTRs, landing survival, lead rates and qualification rates are assumptions. Real fields needed: campaign and creative IDs, platform impressions, clicks and spend, landing page views with load time, lead events with timestamp and source, qualified or sales-accepted flag from CRM or WhatsApp chat outcome, vertical, city and budget. Qualification here is a simulated rate; on real data lead quality must come from the SMB or CRM, otherwise CPL optimisation buys cheap junk leads. Benchmarks need minimum campaign and spend thresholds per vertical and city tier before being shown to advertisers, and seasonality such as festivals and admissions cycles should be split out.

## How I would explain it in an interview

"I split the lead funnel into stages because each stage has a different owner and a different fix. The creative owns CTR, the landing owns click-to-view, and the CTA and form own view-to-lead. In the simulated data the expensive leak is click-to-view on website landing pages, where about 38% of paid clicks never become a page view, and Learn More CTAs roughly double cost per lead against WhatsApp. I also benchmarked CPL by vertical because real estate at about INR 1,717 and restaurants at about INR 96 cannot share a target. Then I priced the three default fixes at the same spend: about 19% more leads and 16% lower CPL. On real data the first thing I would wire up is qualified-lead feedback from the SMB, so we optimise cost per qualified lead and not just cheap leads."

## Files

- `analysis.py`: simulation and analysis, fixed seed.
- `simulated_campaigns.csv`: simulated campaign funnel panel, labelled SIMULATED.
- `vertical_cpl_benchmarks.csv`: funnel conversion, CPL and CPL percentiles by vertical.
- `funnel_by_landing_type.csv`, `funnel_by_cta.csv`, `funnel_by_form_length.csv`: stage conversion and CPL cuts.
- `overall_funnel_leakage.csv`: stage volumes and losses.
- `leakage_fix_scenarios.csv`: same-spend fix scenarios.
- `summary.csv` and `findings.md`: headline computed numbers and full findings.

## Skills and keywords shown

Cost per lead, cost per qualified lead, ad funnel leakage, landing page conversion, CTA performance, vertical benchmarks, lead generation analytics, scenario analysis, Python with pandas and numpy.
