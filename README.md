# Zocket Data Analyst: AI Ad Creation for SMBs, Analysis Projects

Three analysis projects built for Harsh's Data Analyst pitch to Zocket, an AI ad creation platform for SMBs. The angle is campaign ROI, creative performance, ROAS and SMB advertiser cohorts. Each project is a runnable Python script (pandas and numpy) that generates clearly simulated data with a fixed seed, runs a real analysis, and writes CSV outputs plus a `findings.md` with computed numbers.

## Simulated data statement

Every number in this folder comes from SIMULATED data generated inside the scripts. Nothing here is Zocket data or any real advertiser data, nobody was contacted, and no external data was used. Every CSV carries a `data_label` column set to SIMULATED. The projects show method and judgement: what Harsh would build in the first weeks with real creative, campaign and advertiser data, and how he would read the results.

## Index

| # | Project | Folder | Question it answers |
|---|---------|--------|---------------------|
| 1 | AI Creative Attribute and ROAS Budget Reallocation Analyser | `01-ai-creative-attribute-roas-budget-reallocation-analyser/` | Which AI creative attributes convert for SMBs, and what is budget reallocation from weak to strong creatives worth in ROAS? |
| 2 | SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker | `02-smb-advertiser-first-month-roas-retention-spend-expansion/` | Does first-month ROAS predict retention and spend expansion, and what is early onboarding and creative-refresh intervention worth in retained spend? |
| 3 | Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark | `03-vertical-cost-per-lead-ad-funnel-leakage-benchmark/` | Where does the SMB lead funnel leak, what does a lead cost by vertical, and what are landing, CTA and form fixes worth? |

Each project folder contains `README.md` (question, simulated data, method, finding, action, impact, limitations, real fields that would replace assumptions, interview explanation), `analysis.py`, `findings.md`, a `summary.csv` of headline computed numbers, and the detailed CSV outputs. Re-run any project with `python3 analysis.py` inside its folder. Seeds are fixed, so outputs reproduce exactly. Every generated file is under 2 MB.

## Headline findings (all simulated)

1. AI Creative Attribute and ROAS Budget Reallocation Analyser: UGC-style video with a WhatsApp CTA returns 6.63x ROAS against 3.52x blended across 1,260 simulated creatives, while 245 creatives below 1.0x ROAS absorb 18.1% of spend. Pausing and redeploying that spend at 85% of top-quartile ROAS lifts scenario ROAS 31.5% to 4.63x; a gentler 20% bottom-quartile shift adds INR 3,093,536 at the same spend, up 8.1%.
2. SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker: month-six retention is 91.0% for advertisers above 3.5x first-month ROAS against 34.2% below 1.0x, 51.9% of churn lands by month three, and closing half the weak-band retention gap through guided onboarding and a month-one creative refresh retains INR 6,428,616 of simulated spend, 5.0% of annual managed spend.
3. Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark: cost per lead varies 17.9x by vertical (INR 96 restaurants and cafes to INR 1,717 real estate), website landing pages keep only 62.2% of clicks as views against 91.9% for WhatsApp chat, and fixing landing leakage, CTA choice and form length together cuts blended CPL 15.8% (INR 196 to INR 165) with 15,155 extra leads at the same spend.

## Suggested CV bullets (label simulated wherever used)

AI Creative Attribute and ROAS Budget Reallocation Analyser (simulated data)
- **31.5%** scenario ROAS uplift to **4.63x** from pausing **245** simulated creatives below **1.0x** ROAS that absorbed **18.1%** of spend and redeploying it at **85%** of top-quartile ROAS, supporting a weekly kill-and-shift rule for SMB campaigns.
- **6.63x** ROAS for UGC-style video with a WhatsApp CTA against **3.52x** blended across **1,260** simulated creatives, so I set the default AI creative template to offer-led Hinglish video and kept static Learn More variants as test cells only.
- **8.1%** higher blended ROAS and INR **3,093,536** extra attributed revenue at the same spend when shifting **20%** of bottom-quartile spend to top-quartile patterns in simulation, after assuming only **85%** of top-quartile ROAS on moved budget, so reallocation comes before asking SMBs to spend more.

SMB Advertiser First-Month ROAS, Retention and Spend Expansion Tracker (simulated data)
- INR **6,428,616** of retained simulated spend (**5.0%** of annual managed spend) from closing half the retention gap for weak first-month ROAS bands through guided onboarding and a month-one creative refresh, keeping about **61** extra advertisers active at month six.
- **91.0%** month-six retention for SMB advertisers above **3.5x** first-month ROAS against **34.2%** below **1.0x** in simulation, so I built a day-**30** ROAS triage that triggers a save play for every advertiser below **2.0x**.
- **74.4%** month-six retention with guided setup against **53.2%** self-serve and **69.8%** with a month-one creative refresh against **58.3%** without in simulation, so both fixes were made automatic for weak-ROAS advertisers rather than left to request.

Vertical Cost-per-Lead and Ad Funnel Leakage Benchmark (simulated data)
- **15.8%** lower blended cost per lead (INR **196** to INR **165**) and **15,155** extra leads (**18.8%** more) at the same simulated spend from fixing landing leakage, CTA choice and form length together, so those defaults come before any budget-increase ask.
- **62.2%** click-to-view survival on website landing pages against **91.9%** for WhatsApp chat across **1,500** simulated campaigns, with website CPL at INR **356** against INR **150** for WhatsApp chat, so new SMBs default to WhatsApp or instant forms unless their site passes a speed check.
- **17.9x** cost-per-lead spread by vertical in simulation, from INR **96** in restaurants and cafes to INR **1,717** in real estate, so I built vertical CPL percentile benchmark bands for the SMB dashboard instead of one platform-wide target.

## Keyword coverage (each term maps to a computed output)

Campaign ROI, ROAS, creative performance, AI creative attributes, CTR, CPC, CPA, budget reallocation, cost per lead, cost per qualified lead, ad funnel leakage, landing page conversion, CTA performance, vertical benchmarks, SMB advertiser cohorts, advertiser retention, churn timing, spend expansion, onboarding analysis, creative refresh, retained spend, scenario analysis, dummy-variable regression, dashboard metrics, Python, pandas, numpy. No term claims real Zocket performance; all data is simulated and labelled as such.
