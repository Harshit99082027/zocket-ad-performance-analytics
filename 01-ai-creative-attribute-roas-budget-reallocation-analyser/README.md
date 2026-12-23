# AI Creative Attribute and ROAS Budget Reallocation Analyser

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (20261223) in `analysis.py`. It is not Zocket data, not any real advertiser data, and no advertiser in it exists. Every CSV carries a `data_label` column set to SIMULATED. The point is to show the method a data analyst would use on real creative-level ad data for an AI ad creation platform serving SMBs.

## Question

Which AI creative attributes actually convert for SMB advertisers, and what happens to blended ROAS and campaign ROI if budget moves from weak creatives to strong ones instead of asking SMBs to spend more?

## Data (simulated)

1,260 simulated creatives from 420 SMB advertisers across six verticals (restaurant and cafe, salon and beauty, coaching and education, retail and fashion, clinic and healthcare, home services). Each creative has a format (UGC-style video, product demo video, static image, carousel), hook type, CTA, language, offer flag, spend, impressions, clicks, conversions and attributed revenue. Total simulated spend is INR 10,848,622 and attributed revenue is INR 38,216,755, a blended ROAS of 3.52x.

## Method

- Spend-weighted ROAS, CTR, CPC and CPA by creative format, hook, CTA, language, offer flag and vertical, plus a full format-by-CTA matrix. Spend weighting matters because a high-ROAS creative on tiny spend should not outrank a proven one.
- A log-ROAS regression (numpy least squares) with format, hook, CTA, language and vertical dummies plus log spend, to check whether attribute gaps survive controlling for vertical mix and spend level. R-squared is 0.35.
- Same-spend budget reallocation scenarios: shift 10% or 20% of bottom-quartile spend into top-quartile creative patterns, and pause all sub-1.0x creatives and redeploy. Moved budget is assumed to earn only 70% to 85% of current top-quartile ROAS to allow for diminishing returns.

Run it with `python3 analysis.py`. It uses pandas and numpy, the seed is fixed, and it rewrites every CSV plus `findings.md` in this folder.

## Finding

UGC-style video with a WhatsApp CTA returns 6.63x ROAS against 3.52x blended, while static image with Learn More returns 1.02x. Offer-led hooks (4.64x) and Hinglish copy (3.89x) lead their cuts, and WhatsApp is the strongest CTA at 4.48x against 2.25x for Learn More. In the regression, UGC-style video carries an approximate 126% ROAS effect against the carousel baseline after controlling for vertical and spend, so the format gap is not just vertical mix. Meanwhile 245 creatives below 1.0x ROAS still absorb INR 1,964,043, which is 18.1% of all spend. Top-quartile creatives return 7.89x spend-weighted against 0.70x in the bottom quartile, so the problem is creative allocation, not total budget.

## Action recommended

Make the winning pattern the default AI creative template for new SMB campaigns: UGC-style or demo video, offer-led hook, WhatsApp CTA, Hinglish copy, with static Learn More variants generated only as a deliberate test cell. Add a weekly creative kill rule that pauses sub-1.0x creatives after a minimum spend threshold and auto-shifts freed budget to the advertiser's own top creative before any budget-increase conversation. Report ROAS, CPA and CTR by creative attribute in the advertiser dashboard, not only by campaign.

## Impact (simulated scenario)

Shifting 20% of bottom-quartile spend at 85% marginal ROAS adds INR 3,093,536 of attributed revenue at the same spend and lifts blended ROAS from 3.52x to 3.81x, up 8.1%. Pausing every sub-1.0x creative and redeploying that spend adds INR 12,048,489 and takes ROAS to 4.63x, up 31.5%. For an SMB platform, higher advertiser ROAS is also a retention lever, because advertisers who see return keep spending.

## Limitations and real fields that would replace assumptions

Simulated attribute effects, CPMs, CTRs, conversion rates and order values are assumptions. Real fields needed: creative_id and attribute tags from the AI generator, platform impressions, clicks, spend and frequency by day, conversion events with attribution window, order or lead value from CRM or WhatsApp, advertiser vertical, city and budget cap. ROAS here is attributed revenue over spend with no incrementality test, no view-through split and no creative fatigue curve. On real data I would add days-since-launch fatigue, frequency caps and a holdout or geo split before claiming causal lift. The reallocation scenario is a planning bound, not a promise, because real marginal ROAS falls as audiences saturate.

## How I would explain it in an interview

"I built this on simulated data to practise the first analysis I would run on creative-level ad data. The headline is that allocation beats budget: the top creative quartile returns about 7.9x and the bottom about 0.7x inside the same advertiser base, and 18% of spend sits below 1.0x ROAS. The attribute cuts and the regression agree that UGC-style video, a WhatsApp CTA, an offer-led hook and Hinglish copy carry the signal, which is exactly the default template I would ask the AI generator to produce. Then I priced the fix at the same spend, with a diminishing-returns haircut, so the recommendation is a kill-and-shift rule the product can automate rather than a request for SMBs to spend more. With real data my first checks would be attribution window, creative fatigue by days since launch, and a holdout before calling any of it causal."

## Files

- `analysis.py`: simulation and analysis, fixed seed.
- `simulated_creatives.csv`: simulated creative-level panel, labelled SIMULATED.
- `attribute_performance.csv`: ROAS, CTR, CPC and CPA by attribute.
- `format_cta_matrix.csv`: spend-weighted ROAS for every format and CTA combination.
- `attribute_regression.csv`: log-ROAS dummy regression coefficients.
- `budget_reallocation_scenarios.csv`: same-spend reallocation scenarios.
- `summary.csv` and `findings.md`: headline computed numbers and full findings.

## Skills and keywords shown

Creative performance analysis, ROAS, campaign ROI, CTR, CPC, CPA, budget reallocation, scenario analysis, dummy-variable regression, SMB advertising, Python with pandas and numpy.
