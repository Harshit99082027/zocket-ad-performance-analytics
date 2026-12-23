# SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker

## Simulated data statement

All data in this project is SIMULATED with a fixed seed (20261224) in `analysis.py`. It is not Zocket data, not any real advertiser data, and no advertiser in it exists. Every CSV carries a `data_label` column set to SIMULATED. The point is to show how a data analyst would connect early campaign ROI to advertiser retention and retained spend for an AI ad platform serving SMBs.

## Question

Does first-month ROAS predict whether an SMB advertiser keeps spending and expands budgets, when does churn actually happen, and what is early intervention (guided onboarding plus a creative refresh) worth in retained spend?

## Data (simulated)

1,000 simulated SMB advertisers across six verticals and 12 signup months, tracked for 12 months each from signup. Each advertiser has an onboarding type (guided setup or self-serve), a month-one creative refresh flag, first-month spend and first-month ROAS, then a monthly panel of active status, spend and creative refresh. Total simulated managed spend over 12 months is INR 128,194,733.

## Method

- Advertisers are split into four first-month ROAS bands (below 1.0x, 1.0x to 2.0x, 2.0x to 3.5x, above 3.5x) and retention is read at months 3, 6 and 12, with a spend expansion index comparing survivor spend in month 7 against month 1.
- Signup-month cohort retention, churn timing, and onboarding, creative refresh and vertical cuts separate the early-warning signal from the levers a team can actually pull.
- An early-intervention scenario values guided onboarding plus a month-one creative refresh for the two weak bands, assuming it closes only half the month-6 retention gap to the next band up, and valuing saved advertisers at their own band's survivor spend rather than top-band spend.

Run it with `python3 analysis.py`. It uses pandas and numpy, the seed is fixed, and it rewrites every CSV plus `findings.md` in this folder.

## Finding

First-month ROAS splits retention sharply: below 1.0x advertisers retain at 34.2% by month 6 and 14.1% by month 12, against 91.0% and 82.5% above 3.5x. The top band also spends INR 200,518 over 12 months on average, 4.05x the INR 49,571 of the weak band, because survivors expand budgets (month 7 spend index 1.35 against 0.66 for the weak band). Churn is front-loaded: 520 advertisers churn inside 12 months and 51.9% of that churn lands by the end of month 3. Guided setup retains at 74.4% at month 6 against 53.2% self-serve, and a month-one creative refresh retains at 69.8% against 58.3% without. The weak bands are large, not an exception list: 184 advertisers start below 1.0x and 380 more between 1.0x and 2.0x.

## Action recommended

Score every new SMB at day 30 on first-month ROAS band. Below 2.0x triggers a named save play inside week 5: guided review call, fresh creative set in the winning format, budget shifted to the best creative, and a WhatsApp CTA check. Make the month-one creative refresh automatic for weak-ROAS advertisers instead of waiting for the SMB to ask, since fresh AI creative is cheap to generate and losing the advertiser is not. Report retention and spend expansion by first-month ROAS band in the monthly business review, so product and growth see retained spend, not only new signups.

## Impact (simulated scenario)

Closing half the month-6 retention gap for the two weak bands keeps about 61 extra advertisers active at month 6 and retains INR 6,428,616 of spend over months 4 to 12, equal to 5.0% of total simulated annual managed spend, with no extra acquisition cost.

## Limitations and real fields that would replace assumptions

Simulated ROAS bands, churn hazards, spend growth and onboarding effects are assumptions, and the onboarding and refresh gaps are associations, not causal proof; guided advertisers may simply be bigger or more serious at signup. Real fields needed: advertiser signup date, onboarding type and completion, daily spend by campaign, attributed revenue or lead value for ROAS, creative refresh timestamps, plan and billing status, failed payments, vertical and city. Churn here means no later spend; real data must separate paused advertisers, seasonal SMBs and failed-payment churn. First-month ROAS is noisy for low-spend SMBs, so I would add a minimum spend threshold and a week-2 leading indicator such as CTR and cost per lead before labelling an advertiser weak.

## How I would explain it in an interview

"The idea is that month-one ROAS is an early-warning score for the whole advertiser relationship. In the simulated panel, advertisers above 3.5x in month one retain at 91% by month six and spend about four times more over a year than advertisers below 1.0x, who retain at 34%. Most churn happens by month three, so a save play has to start at day 30, not in a quarterly win-back. Guided onboarding and an early creative refresh are the two levers associated with better retention, and I priced a conservative version of that intervention at about INR 64 lakh of retained spend. On real data I would first check selection bias in who gets guided onboarding, then run the save play as a controlled rollout so the retained spend claim is causal."

## Files

- `analysis.py`: simulation and analysis, fixed seed.
- `simulated_advertisers.csv` and `simulated_advertiser_months.csv`: simulated advertiser panel, labelled SIMULATED.
- `roas_band_retention_expansion.csv`: retention and spend expansion by first-month ROAS band.
- `signup_cohort_retention.csv`: retention by signup month and age.
- `onboarding_refresh_vertical_segments.csv`: onboarding, refresh and vertical cuts.
- `churn_timing.csv`: when churn happens.
- `early_intervention_scenario.csv`: retained-spend scenario with assumptions.
- `summary.csv` and `findings.md`: headline computed numbers and full findings.

## Skills and keywords shown

SMB advertiser cohorts, retention analysis, churn timing, spend expansion, first-month ROAS, onboarding analysis, creative refresh, retained spend scenario, Python with pandas and numpy.
