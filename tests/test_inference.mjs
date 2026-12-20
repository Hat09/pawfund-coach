// Parity + sanity tests: JS inference must match the Python notebook exactly
// for the documented draft campaign (P=23.1%, ratio=0.44).
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { predict, rankedFixes, encode } = require('../app/app.js');

const draft = { goal_usd:1800, duration_days:30, photos:2, story_words:120,
  updates_per_week:0.5, followers:650, past_campaigns:2, past_success_rate:0.4,
  urgency:2, has_video:0, share_channels:1, matching_sponsor:0,
  weekend_launch:0, need_type:'vet', species:'dog' };

let fail = 0;
const check = (name, cond) => { console.log((cond ? 'PASS' : 'FAIL') + ' ' + name); if (!cond) fail++; };

check('18 features', encode(draft).length === 18);
const r = predict(draft);
check('draft p ≈ 0.231 (notebook parity)', Math.abs(r.p - 0.2312) < 0.001);
check('draft ratio ≈ 0.440 (notebook parity)', Math.abs(r.ratio - 0.4398) < 0.001);
check('p in (0,1)', r.p > 0 && r.p < 1);

const fixes = rankedFixes(draft);
check('fixes ranked descending', fixes.every((f, i) => i === 0 || fixes[i-1].gain >= f.gain));
check('top fix is matching sponsor', fixes[0].id === 'matching');
check('all gains positive', fixes.every(f => f.gain > 0));

// monotonicity sanity: more photos / smaller goal never hurt
check('more photos helps', predict({...draft, photos:6}).p > r.p);
check('smaller goal helps', predict({...draft, goal_usd:600}).p > r.p);
check('edge: zero followers ok', Number.isFinite(predict({...draft, followers:0}).p));
check('edge: huge goal ok', Number.isFinite(predict({...draft, goal_usd:100000}).p));

process.exit(fail ? 1 : 0);
