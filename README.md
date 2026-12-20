# PawFund Coach — PetFinder.my AI Fur Good (Kaggle) entry

A fundraising coach for animal shelters and rescuers that costs ~nothing to run:
a static web page with an 18-feature logistic-regression + ridge model running
entirely in the browser. Target: **Budget Deployment Award** (+ Main Track).

## What it does
1. **Campaign coach** — a shelter drafts a campaign (goal, photos, story, update
   cadence, audience, urgency…). The model predicts P(reach goal) and the expected
   amount raised, then ranks concrete fixes by counterfactual gain
   (e.g. matching sponsor +17.7 pts, 6 photos +12.6 pts on the sample draft).
   Clicking a fix applies it and re-scores live.
2. **Donor board** — campaigns ranked by urgency × P(success); simulated donations,
   matching sponsors double gifts. No real payment processing in the demo.
3. **Cost panel** — hosting $0 (static free tier), inference $0 (client-side),
   model coefficients 1.2 KB.

## Model & data honesty
Training data is **synthetic** (6,000 campaigns, seed 42, documented generative
process in the notebook) because scraping PetFinder.my is prohibited and no real
campaign dataset is public. Held-out test (n=1,200): **AUC 0.7525** vs 0.7211 hand
heuristic and 0.5 base rate; logloss 0.5682; Brier 0.194; raised-ratio MAE 0.198
vs 0.254 mean baseline; calibration is tight. Metrics validate the pipeline, not
real-world accuracy — retrain on consented shelter history before deployment.

## Layout
- `app/` — static demo (`index.html`, `app.js`, `styles.css`, `model.json`).
  Open `index.html` or serve the folder with any static host.
- `notebook/pawfund_coach.ipynb` — end-to-end training/validation/export notebook
  (numpy/pandas only; runs on Kaggle as-is). `build_notebook.py` regenerates it,
  `run_notebook.py` executes cells locally and embeds outputs.
- `docs/` — Kaggle writeup (≤1,500 words), video script (≤3 min),
  cost estimate, verified rules.
- `tests/test_inference.mjs` — JS↔Python parity + sanity tests (`node tests/test_inference.mjs`).

## Deadlines (WIB)
Entry/rules acceptance: **22 Feb 2027 06:59**. Final submission: **1 Mar 2027 06:59**.
Demo link must stay online through judging (winners ~30 Apr 2027).
