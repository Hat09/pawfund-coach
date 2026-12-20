# PawFund Coach — Operating Cost Estimate

**Headline: infrastructure cost is $0 per 1,000 active users per month.** The app is a static page (~15 KB total: HTML + CSS + JS + 1.2 KB model JSON) on free-tier static hosting, and all ML inference runs in the user's browser. The only cost that scales is the payment processor's percentage fee, which is deducted from donations only when money is actually raised — shelters pay nothing out of pocket.

> ⚠️ **Assumptions are marked [A] throughout.** Prices for third-party services (hosting overages, payment processing) are illustrative planning figures, not quotes; verify current pricing before deployment. Donation scenarios are conservative illustrations, not forecasts.

## 1. Cost per 1,000 active users / month

| Cost item | Basis | Cost / 1,000 active users / month |
|---|---|---|
| Static hosting | Free tier (e.g., GitHub Pages / Cloudflare Pages / Netlify free plans) [A] | **$0.00** |
| ML inference | 100% in-browser (logistic + ridge, 18 features, dot product) | **$0.00** |
| Model storage/delivery | 1.2 KB JSON, part of the static page | **$0.00** |
| Database / backend servers | None — no server, no database, drafts never leave the device | **$0.00** |
| Paid APIs | None used | **$0.00** |
| Bandwidth | ~15 KB page [A: uncompressed total of HTML/CSS/JS/model; less when gzipped and cached]. 1,000 users × ~3 page loads/month [A] × 15 KB ≈ **45 MB/month** — far inside free-tier allowances (typically tens to hundreds of GB) [A] | **$0.00** |
| Domain (optional) | ~$10–15/year for a custom domain [A]; a free platform subdomain costs $0 | $0.00–$1.25/month total, not per user |
| **Total infrastructure** | | **≈ $0 per 1,000 active users / month** |

Even the optional domain, spread over 1,000 users, is about a tenth of a cent per user per month — and it is avoidable entirely on a free subdomain.

## 2. Scaling scenarios (infrastructure only)

Bandwidth math: page ~15 KB [A], ~3 page loads per active user per month [A], before gzip/caching savings (repeat visits largely serve from browser cache, so real transfer is lower).

| Active users / month | Page loads / month [A] | Bandwidth / month | Hosting tier needed | Est. infrastructure cost / month |
|---|---|---|---|---|
| 1,000 | 3,000 | ~45 MB | Free tier | **$0** |
| 10,000 | 30,000 | ~450 MB | Free tier | **$0** |
| 100,000 | 300,000 | ~4.5 GB | Free tier (within typical free allowances) [A] | **$0** |
| 1,000,000 | 3,000,000 | ~45 GB | Free tier or entry paid tier [A] | **$0 to a few dollars** [A] |

There is no per-request compute bill at any scale, because there is no server-side compute: each additional user brings their own device to run inference on. Costs stay flat while usage grows — the opposite of an API-metered design.

## 3. Payment processing cost (the only variable cost)

In production, donations are processed by a regulated payment processor; card data never touches our page.

| Item | Treatment |
|---|---|
| Who pays | The donation itself — the processor deducts its percentage fee before payout. Shelters pay no subscription, listing fee, or out-of-pocket charge. |
| Illustrative fee [A] | ~2.9% + $0.30 per transaction is a common card-processing structure [A — verify current processor/regional pricing; local payment methods in Malaysia/Southeast Asia may differ]. |
| Matching sponsor gifts | Charged through the same processor to the sponsor and paid to the same verified shelter account; same percentage fee applies [A]. |
| Payout | Remainder goes directly to the shelter/rescuer's KYC-verified bank account. PawFund Coach does not hold funds. |
| Platform fee | $0 by design. If sustainability funding is ever needed, an optional donor-side tip at checkout (disclosed pre-payment) — never a deduction from the shelter. |

Note the alignment: processing cost is incurred **only when a donation succeeds**, and is proportional to funds raised. No donations → no processing cost. It can never put a shelter in debt.

## 4. Funds raised vs. cost (conservative scenarios)

Illustrative scenarios [A] — deliberately modest conversion and gift sizes, to show the margin structure rather than predict performance:

| Scenario [A] | Active users / month | Donor conversion [A] | Avg. gift [A] | Gross raised / month | Processor fees (~2.9% + $0.30) [A] | Net to shelters | Infrastructure | Net-to-shelters : infrastructure |
|---|---|---|---|---|---|---|---|---|
| Small pilot | 1,000 | 1% (10 donors) | $10 | $100 | ~$5.90 | ~$94 | $0 | ∞ (cost is $0) |
| Growing | 10,000 | 1% (100 donors) | $15 | $1,500 | ~$73.50 | ~$1,427 | $0 | ∞ |
| Established | 100,000 | 1% (1,000 donors) | $15 | $15,000 | ~$735 | ~$14,265 | $0 | ∞ |
| Established + matching | 100,000 | 1% (1,000 donors) | $15 + $15 match [A: all gifts matched] | $30,000 | ~$1,470 | ~$28,530 | $0 | ∞ |

Matching-sponsor funds are additional money from sponsors, shown separately because they depend on sponsor recruitment, not just donor traffic. Even without matching, and even at the smallest pilot scale, net funds reaching shelters exceed infrastructure cost by an unbounded ratio because infrastructure cost is zero. If a paid hosting tier or domain is ever added (a few dollars/month [A]), a single average donation covers it.

## 5. What is NOT included (honest exclusions)

- **Human time:** shelter onboarding, KYC support, abuse review, and model retraining on consented partner-shelter data are volunteer/maintainer time, not infrastructure cost. At large scale, moderation/review would be the first real operating expense — a people cost, not a compute cost.
- **Processor account requirements:** payout/KYC compliance is handled by the processor; any processor-imposed minimums or regional fees are [A] and must be verified per country.
- **Marketing:** assumed organic (shelter networks, PetFinder.my community); no paid acquisition in these scenarios [A].
- **Tax/legal:** donation receipts and charity-law compliance vary by jurisdiction and are out of scope for this estimate; the processor's tooling covers part of this [A].

## 6. Summary

| Question | Answer |
|---|---|
| Cost per 1,000 active users / month | **$0** (static free-tier hosting, in-browser inference, ~45 MB bandwidth) |
| Cost at 10k / 100k users / month | **$0 / $0** on free tiers [A]; a few dollars/month at most if paid bandwidth is ever needed [A] |
| What scales with success? | Only the processor's % fee, deducted from donations, only when money is raised [A] |
| What do shelters pay? | Nothing out of pocket — no subscription, no listing fee, no platform cut |
| Margin | Funds to shelters exceed infrastructure cost at every scale modelled, including a 1,000-user pilot |
