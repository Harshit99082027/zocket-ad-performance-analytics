# Findings: Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark

All data in this project is SIMULATED with a fixed seed (20261225). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- 1,500 simulated SMB lead-generation campaigns spent INR 15,858,313 for 81,697,467 impressions, 1,183,478 clicks, 978,036 landing views, 80,740 leads and 43,481 qualified leads.
- Blended cost per lead is INR 196 and cost per qualified lead is INR 365. The funnel converts at 1.45% impression to click, 82.6% click to landing view, 8.3% view to lead and 53.9% lead to qualified.
- Cost per lead varies 17.9x by vertical, from INR 96 in Restaurant and Cafe to INR 1,717 in Real Estate, so a single platform-wide CPL target would mislead every SMB conversation.

## Finding 1: the click-to-view stage is where website landing pages bleed

- Website landing pages keep only 62.2% of clicks as landing views, against 92.0% for WhatsApp chat and 86.9% for instant lead forms. Those lost clicks were already paid for.
- WhatsApp chat is the cheapest landing route at INR 150 per lead, against INR 356 for website landing pages. For an SMB with a slow mobile site, the landing choice is a CPL decision, not a branding preference.
- Lifting website campaigns to instant-form click-to-view performance, holding their own view-to-lead rate, adds about 4,490 leads at the same spend and cuts blended CPL by 5.3%.

## Finding 2: CTA and form length quietly set the CPL

- WhatsApp CTA campaigns cost INR 166 per lead against INR 348 for Learn More, a 2.1x gap. Moving Learn More campaigns to WhatsApp-level view-to-lead performance adds about 7,897 leads at the same spend in scenario terms.
- Long lead forms leak the same way: shortening 7+ field forms to 2-field performance adds about 2,768 leads at the same spend. Every extra field is a tax on a small advertiser budget.
- 16 campaigns (1.1%) produced zero leads at all. On real data those need a same-week alert, because an SMB who sees spend with no leads is the advertiser most likely to churn.

## Action recommended

- Default new SMB lead campaigns to WhatsApp chat or instant lead form, 2-field forms and a WhatsApp or Book Now CTA. Offer a website landing page only after a mobile speed check passes.
- Show each SMB a vertical CPL benchmark band (p25, median, p75 from vertical_cpl_benchmarks.csv) inside the dashboard, with their funnel stage conversion against the vertical median, so the fix is obvious: creative, landing or form.
- Alert on zero-lead spend and on click-to-view below the vertical median within the first week, while budget can still be saved.

## Impact scenario (simulated, assumptions stated)

- The three fixes together (landing leakage, CTA swap, shorter forms, simple sum with overlaps not removed) add about 15,155 leads at the same spend, up 18.8%, and cut blended CPL from INR 196 to INR 165, a 15.8% reduction.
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
