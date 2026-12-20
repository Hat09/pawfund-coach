# PawFund Coach — Demo Video Script (≤ 3 minutes)

**Target runtime:** 2:45–2:55. **Format:** screen recording of the live app + voiceover (or captions). No face camera required. Record at 1080p, browser zoom ~110% so numbers are readable. Keep the cursor visible and move slowly; pause ~1 second after each click so viewers can read the new score.

**Prep before recording:** open the live app with the default draft loaded (vet campaign, $1,800 goal, 2 photos, updates 0.5×/week — this scores 23.1%). Close other tabs. Have the donor board section ready to scroll to.

---

## Segment 1 — The problem (0:00–0:25)

**On screen:** App header and tagline. Slow scroll from the title to the campaign form. Do not click yet.

**Narration:**
> "Small shelters don't fail at fundraising because donors don't care. They fail because a campaign launches with a goal that's too big, too few photos, and no update plan — and nobody tells them before they publish. PawFund Coach tells them. It's a fundraising coach for shelters and rescuers that runs entirely in the browser, at zero operating cost."

## Segment 2 — Score a weak draft (0:25–0:55)

**On screen:** The pre-filled draft: "Emergency surgery for Milo", vet care, $1,800 goal, 2 photos, updates 0.5×/week. Point at each field as it's mentioned, then point at the result: **23.1%** chance of reaching the goal, plus the expected amount raised.

**Narration:**
> "Here's a typical draft: emergency vet surgery, an eighteen-hundred-dollar goal, two photos, updates twice a month. The model — logistic regression, eighteen features, running right here in the browser — gives it a twenty-three percent chance of reaching its goal. That's the honest answer most shelters never get."

## Segment 3 — Ranked fixes, click to apply (0:55–1:40)

**On screen:** The ranked recommendation list. Read the top items as the cursor moves down: matching sponsor +17.7 points, halve the goal +16.2, photos to 6 +12.6, updates 3×/week +12.1. **Click "add a matching sponsor"** — show the form update and the score jump. Then **click the photos recommendation** — score jumps again. End on the improved score.

**Narration:**
> "But a score alone doesn't help. So PawFund Coach re-scores concrete fixes and ranks them by impact. A matching sponsor: plus seventeen point seven. Halving the goal: plus sixteen. Six photos instead of two: plus twelve point six. Updating three times a week: plus twelve. And these aren't static tips — click one, and it's applied to your draft instantly. Watch the probability climb. In under a minute, a weak draft becomes a fundable campaign."

## Segment 4 — The donor side (1:40–2:10)

**On screen:** Scroll to the donor board. Point at the ranking (urgency × P(success)). Make a **simulated donation** to a campaign with a matching sponsor and show the gift being doubled. Make clear on screen/narration that donations are simulated in the demo.

**Narration:**
> "Donors see the other side: campaigns ranked by urgency times probability of success, so money flows where it's both pressing and likely to complete. Donations here are simulated — including the matching sponsor doubling your gift. In production, gifts go through a payment processor straight to the shelter's verified bank account. We never hold the money, and shelters pay nothing."

## Segment 5 — Honest data, real validation (2:10–2:35)

**On screen:** Briefly show the notebook (title + metrics table) or a simple metrics slide: AUC 0.7525, calibration 0.507 predicted vs 0.495 actual, heuristic baseline 0.7211. Keep it to one screen; do not scroll code.

**Narration:**
> "We're honest about the data: real campaign data isn't public, and scraping PetFinder.my is against the rules, so we trained on six thousand documented synthetic campaigns. On twelve hundred held-out campaigns, the model scores an AUC of zero point seven five, beats a hand-written heuristic, and is well calibrated — when it says fifty percent, it means fifty percent. Next step: retrain on consented data from partner shelters."

## Segment 6 — Zero cost, closing (2:35–2:55)

**On screen:** Back to the app header / improved campaign score. End card (last 3 seconds): project name + live link + "Static hosting · in-browser ML · $0 to run".

**Narration:**
> "The whole model is one point two kilobytes of JSON. Hosting is static and free-tier. Inference costs nothing, forever — so this can stay online for every shelter that needs it. PawFund Coach: good advice, delivered free, at the moment it can still change the outcome. That's AI fur good."

---

## Production notes

- **Captions:** burn in or upload captions; judges may watch muted (Top 100 screening is from video). Every number spoken should also be visible on screen.
- **Numbers check before recording:** 23.1% start; +17.7 / +16.2 / +12.6 / +12.1 recommendations; AUC 0.7525; heuristic 0.7211; calibration 0.507 vs 0.495; 6,000 training / 1,200 test; 1.2 KB model. If the live app shows different values, re-record narration to match the screen — never the reverse.
- **Do not show:** real payment details, personal accounts, or any real donation. Simulated donations only, and say so.
- **Audio:** quiet room, steady pace (~150 words/minute; script above is ~430 words ≈ 2:52 at that pace — trim pauses, not content, if over 3:00).
- **Upload:** YouTube (unlisted or public per competition rules), title "PawFund Coach — PetFinder.my AI Fur Good", link added to the Kaggle Writeup media gallery.
