# Findings: SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker

All data in this project is SIMULATED with a fixed seed (20261224). It is not Zocket data and not any real advertiser data. Every figure below is computed by analysis.py from that simulated data.

## Headline (simulated)

- 1,000 simulated SMB advertisers are tracked for 12 months from signup, managing INR 128,194,733 of simulated ad spend in total.
- First-month ROAS splits retention brutally: advertisers below 1.0x ROAS in month 1 retain at 34.2% by month 6 and 14.1% by month 12, against 91.0% and 82.5% for advertisers above 3.5x.
- The same split drives spend value: an above-3.5x advertiser spends INR 200,518 over 12 months on average, 4.0x the INR 49,571 of a below-1.0x advertiser, because survivors also expand budgets (month 7 spend index 1.35 against month 1, versus 0.66 for the weak band).

## Finding 1: month 1 ROAS is an early-warning score, and churn is front-loaded

- Retention rises monotonically across the four first-month ROAS bands at months 3, 6 and 12 (see roas_band_retention_expansion.csv), so a single month-1 ROAS read is enough to triage which new SMBs need help first.
- 520 of 1,000 simulated advertisers churn inside 12 months, and 51.9% of that churn happens by the end of month 3. A save play that starts in month 4 is talking to a base that has already left.
- The weak band is not small: 184 advertisers (18.4% of signups) start below 1.0x ROAS, and the 1.0x to 2.0x band adds 380 more, so a large share of intake needs intervention, not a small exception list.

## Finding 2: guided onboarding and an early creative refresh are the levers

- Guided-setup advertisers retain at 74.4% at month 6 against 53.2% for self-serve, and start with higher first-month ROAS (2.67x against 1.96x on average).
- Advertisers whose creative was refreshed in month 1 retain at 69.8% at month 6 against 58.3% without a refresh. Fresh AI creative is cheap to generate; losing the advertiser is not.
- These are associations in simulated data, not causal proof. On real data I would check whether guided advertisers were simply bigger or more serious at signup before crediting onboarding alone.

## Action recommended

- Score every new SMB at day 30 on first-month ROAS band. Below 2.0x triggers a named save play inside week 5: guided review call, fresh creative set in the winning format, budget shifted to the best creative, and a WhatsApp CTA check.
- Make a month-1 creative refresh automatic for every advertiser below 2.0x ROAS instead of waiting for the SMB to ask.
- Report retention and spend expansion by first-month ROAS band in the monthly business review, so product and growth see retained spend, not only new signups.

## Impact scenario (simulated, assumption stated)

- If guided onboarding plus a month-1 creative refresh closed only half the month-6 retention gap between each weak band and the next band up, about 61 extra advertisers would still be active at month 6 and retained spend over months 4 to 12 would be INR 6,428,616, equal to 5.0% of total simulated 12-month managed spend, with no extra acquisition cost.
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
