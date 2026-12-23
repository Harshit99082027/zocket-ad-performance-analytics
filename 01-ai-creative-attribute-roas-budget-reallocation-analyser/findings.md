# Findings: AI Creative Attribute and ROAS Budget Reallocation Analyser

All data in this project is SIMULATED with a fixed seed (20261223). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- 1,260 simulated creatives from 420 SMB advertisers spent INR 10,848,622 and returned INR 38,216,755 in attributed revenue, a blended ROAS of 3.52x.
- Spend-weighted ROAS is 7.89x in the top creative quartile against 0.70x in the bottom quartile, a 11.3x gap inside the same simulated advertiser base. The problem is creative allocation, not total budget.
- 245 creatives (19.4% of creatives) sit below 1.0x ROAS and still absorb INR 1,964,043, which is 18.1% of all spend.

## Finding 1: format and CTA carry the signal, not spend level

- UGC-style video is the strongest format at 5.32x ROAS (CTR 2.30%, CPA INR 281), against Static image at 1.76x. WhatsApp is the strongest CTA at 4.48x against Learn More at 2.25x.
- The best format and CTA combination is UGC-style video with a WhatsApp CTA at 6.63x ROAS on INR 1,162,547 of spend; the weakest cell, Static image with Learn More, returns 1.02x.
- Offer-led hooks lead at 4.64x and Hinglish copy leads languages at 3.89x against English at 2.89x, which fits SMB audiences who buy on a clear offer in the language they speak at home.
- A log-ROAS regression with format, hook, CTA, language and vertical dummies explains R-squared 0.35 of creative-level variation. UGC-style video carries an approximate 126% ROAS effect against the carousel baseline after controlling for vertical and spend, so the format gap is not just vertical mix.

## Finding 2: reallocation beats asking SMBs for more budget

- Shifting 20% of bottom-quartile spend (INR 514,484) into top-quartile creative patterns, assuming the moved budget earns only 85% of current top-quartile ROAS to allow for diminishing returns, adds INR 3,093,536 of attributed revenue at the same total spend and lifts blended ROAS from 3.52x to 3.81x (8.1% uplift).
- Even with stronger diminishing returns at 70% marginal ROAS, the same shift adds INR 2,484,473 and lifts ROAS by 6.5%.
- Pausing every sub-1.0x creative and redeploying that spend into the top-quartile pattern adds INR 12,048,489 and takes blended ROAS to 4.63x (31.5% uplift), before any new advertiser acquisition.

## Action recommended

- Make the winning pattern the default AI creative template for new SMB campaigns: UGC-style or demo video, offer-led hook, WhatsApp CTA, Hinglish copy, with static Learn More variants generated only as a deliberate test cell.
- Add a weekly creative kill rule: pause creatives below 1.0x ROAS after a minimum spend threshold, and auto-shift a fixed share of freed budget to the advertiser's own top creative before asking the SMB to raise budget.
- Report ROAS, CPA and CTR by creative attribute in the advertiser dashboard, not only by campaign, so the SMB sees why budget moved.

## Impact if the pattern held on real data

- Same-spend revenue gain of INR 3,093,536 in the 20% shift scenario and INR 12,048,489 in the pause-and-redeploy scenario, with blended ROAS up 8.1% to 31.5%. For an SMB platform, higher advertiser ROAS is also a retention lever, because advertisers who see return keep spending.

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
