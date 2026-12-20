# PawFund Coach — Fundraising Advice Shelters Can Afford to Run

## The problem

Small shelters and independent rescuers do not fail at fundraising because donors do not care. They fail because a campaign is launched with a goal that is too large, too few photos, no update plan, and no matching sponsor — and nobody tells them before they publish. Large charities have fundraising analysts. A shelter with five volunteers has a phone and hope.

PawFund Coach is a campaign coach that answers two questions before a campaign goes live: *How likely is this campaign to reach its goal?* and *What single change would help most?* It does so at effectively zero operating cost, which is why it is built for the Budget Deployment Award as well as the Main Track.

## What we built

PawFund Coach is a static web app with two sides.

**For shelters and rescuers**, a campaign form (animal, need type, goal, duration, photos, story length, update frequency, audience, matching sponsor, and related fields) is scored instantly by a model running entirely in the browser. It returns:

- **P(reach goal)** — the predicted probability of reaching the funding goal;
- **Expected amount raised** — a second model predicting the raised ratio, converted to dollars;
- **Ranked counterfactual recommendations** — concrete changes ("add a matching sponsor", "halve the goal", "go from 2 to 6 photos", "post updates 3× per week"), each re-scored by the same model and ranked by the percentage-point gain it produces. Clicking a recommendation applies it to the form, so a rescuer can iterate in seconds.

**For donors**, a donor board ranks live campaigns by urgency × P(success), so money flows to campaigns that are both pressing and likely to complete. Donations in this demo are simulated, including a matching-sponsor mechanic that doubles a simulated gift, to show the intended donor experience without moving real money.

There is no server, no database, and no paid API. The page, its styles, its script, and the model coefficients (1.2 KB of JSON) are static files on free-tier hosting. Inference is 100% in-browser: a shelter's draft never leaves their device.

## Data: honest about synthetic training data

Real shelter campaign data is not public, and scraping PetFinder.my is prohibited by the competition rules, so we did not scrape anything. Instead, the training set is **synthetic: 6,000 simulated campaigns generated with seed 42**, with the full generative process documented in the public notebook. The simulation encodes plausible fundraising structure — smaller goals succeed more often, photos and updates help, matching sponsors help most, urgency interacts with need type — plus noise, so the model must learn signal rather than memorize rules.

We are explicit about what this means: the metrics below validate the *pipeline and modelling approach*, not real-world accuracy. The deployment plan is to retrain on consented, anonymized campaign outcomes contributed by partner shelters (goal, features, reached-or-not, amount raised), keeping the same feature schema so the app does not change. Until then, predictions should be read as relative guidance — "this draft is stronger than that draft" — not as guarantees.

## Model and validation

Two small, interpretable models share 18 features: **logistic regression** for P(reach goal) and **ridge regression** for the raised ratio. We chose linear models deliberately: coefficients are tiny enough to ship in 1.2 KB of JSON, inference is a dot product any phone can run, and every recommendation can be explained by re-scoring — there is no black box between a rescuer and the advice.

On a held-out test set of 1,200 campaigns:

| Metric | PawFund Coach | Baseline |
|---|---|---|
| AUC | **0.7525** | 0.5000 (base rate) |
| AUC vs. hand-written heuristic | **0.7525** | 0.7211 |
| Log loss | **0.5682** | — |
| Brier score | **0.194** | — |
| Accuracy | **0.70** | — |
| Raised-ratio MAE | **0.198** | 0.254 (predict-the-mean) |

Calibration matters more than ranking when we show a rescuer a percentage, so we checked it directly: in the 0.4–0.6 predicted-probability bin, mean prediction was 0.507 against an actual success rate of 0.495 — the displayed number means roughly what it says, at least within the synthetic world. The model also beats a hand-tuned heuristic (AUC 0.7211), which is the honest comparison: it learned something a rule-writer would have missed.

A worked example from the live app: a draft veterinary campaign with a $1,800 goal, 2 photos, and updates 0.5×/week scores **23.1%**. The ranked fixes are: add a matching sponsor (**+17.7 points**), halve the goal (**+16.2**), increase photos to 6 (**+12.6**), and update 3×/week (**+12.1**). That ordering — sponsor first, goal size second — is the product.

## Who pays, and how money reaches shelters

**Donors pay; shelters do not.** In production, a donor's gift is processed by a regulated payment processor (e.g., Stripe or a regional equivalent), which deducts its standard percentage fee from the donation. The remainder is paid out to the **verified bank account of the shelter or rescuer** running the campaign — never to us as an intermediary holding funds. A matching sponsor pre-commits a matching pool; when a donor gives, the sponsor's match is charged through the same processor and paid to the same verified shelter account, doubling the gift. PawFund Coach itself charges shelters nothing: no subscription, no listing fee, no cut beyond the processor's fee, because our running cost is approximately zero (below). If a platform fee is ever needed to sustain development, it would be an optional donor-side tip at checkout, disclosed before payment — not a deduction from the shelter.

Verification before payout is the trust layer: a shelter must prove identity and account ownership with the processor's standard KYC before its first payout, and campaign pages show verification status to donors.

## Operating cost vs. funds raised

Because hosting is static and free-tier, and inference happens on the user's device, marginal cost per user is essentially bandwidth for a ~15 KB page. Our detailed estimate (in `cost-estimate.md`) puts infrastructure at **$0 per 1,000 active users per month** on free tiers, and only a few dollars per month even at 100,000 users if paid bandwidth is ever required. The only cost that scales with success is the payment processor's percentage fee, which is paid out of donations and only when money is actually raised. Against even a conservative scenario — a small fraction of visitors donating modest amounts — funds reaching shelters exceed infrastructure cost by orders of magnitude. That asymmetry is the Budget Deployment case: the tool can be left running, for free, indefinitely.

## Anti-bot and abuse safeguards

The demo moves no real money, but production design assumes abuse: processor-hosted checkout (card data never touches our page), KYC-verified payout accounts so fake shelters cannot collect, rate limiting and CAPTCHA on campaign creation and donation endpoints at the processor/edge layer, duplicate-campaign and copied-photo checks before a campaign is listed on the donor board, and manual review for unusually large goals or first-time rescuers. Because scoring runs client-side, we never treat the displayed probability as trusted input for payouts — it is advice, not an authorization.

## Limitations and roadmap

Three limitations are real. First, synthetic training data means real-world accuracy is unproven; retraining on consented shelter outcomes is step one after the competition, with recalibration before any probability is shown as a real-world estimate. Second, 18 structured features cannot capture story quality, photo quality, or community trust — the model advises on the measurable levers only. Third, simulated donations prove the interface, not donor behaviour; the matching and urgency-ranking mechanics need a live pilot with one or two shelters to measure conversion.

The roadmap follows from those limits: partner-shelter data collection with consent, retrain and recalibrate, integrate a payment processor with verified payouts, then localize currency and language for Malaysian and regional rescuers.

## Impact

If PawFund Coach lifts even a small share of failing campaigns into funded ones — by shrinking an unrealistic goal, adding photos, committing to updates, or recruiting a matching sponsor before launch — the gain is measured in surgeries paid for, food bought, and rescues completed, at no cost to the shelters least able to pay. Good advice, delivered free, at the moment it can still change the outcome: that is AI fur good.

<!-- Word count: 1,355 words excluding this comment (limit: 1,500). -->
