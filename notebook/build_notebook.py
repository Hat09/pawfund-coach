"""Build pawfund_coach.ipynb (self-contained, numpy/pandas only)."""
import nbformat as nbf

nb = nbf.v4.new_notebook(metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python", "version": "3.12"}})
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""# PawFund Coach — campaign success model for shelter fundraising
**PetFinder.my AI Fur Good (Kaggle)** · Budget Deployment Award target

A shelter/rescuer enters a draft campaign (goal, photos, story, update cadence, audience).
The model predicts **P(reach goal within the campaign window)** and the **expected fraction
of the goal raised**, then ranks concrete fixes (add photos, post updates, find a matching
sponsor…) by their counterfactual effect on the prediction.

**Why this is near-zero cost:** logistic regression + ridge regression, 18 features.
Coefficients are exported to JSON and inference runs entirely in the donor's/shelter's
browser on a static page. No server, no paid API, no GPU.

**Data honesty:** no real campaign dataset is public and scraping PetFinder.my is
prohibited, so training data is **synthetic**, generated below from a documented process
whose effect directions come from fundraising practice (smaller goals and matching sponsors
help; photos, updates and audience help; urgency helps a little). Metrics therefore measure
how well the model recovers that process and validate the pipeline end to end — they are
**not** a claim about real-world accuracy. The writeup states the real-data validation plan.""")

code("""import json, math
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000

# --- Synthetic campaign generation (documented, seeded) -------------------
goal        = np.exp(rng.normal(np.log(600), 0.9, N)).clip(50, 20000)      # USD
duration    = rng.choice([14, 21, 30, 45, 60], N, p=[.15, .25, .35, .15, .10])
photos      = rng.poisson(3.2, N).clip(0, 12)
story_words = rng.lognormal(np.log(180), 0.7, N).clip(20, 1500).round()
updates     = rng.choice([0, 0.5, 1, 2, 3, 5], N, p=[.18, .22, .28, .18, .09, .05])
followers   = np.exp(rng.normal(np.log(900), 1.4, N)).clip(0, 200000).round()
past_n      = rng.poisson(4, N).clip(0, 40)
past_rate   = rng.beta(2.2, 2.6, N)
urgency     = rng.choice([0, 1, 2, 3], N, p=[.35, .35, .20, .10])          # 3 = critical vet
has_video   = rng.random(N) < 0.28
channels    = rng.integers(0, 5, N)                                          # share channels used
matching    = rng.random(N) < 0.16                                           # matching sponsor
weekend     = rng.random(N) < 0.30
need        = rng.choice(['food', 'vet', 'rescue', 'shelter'], N, p=[.34, .30, .20, .16])
species     = rng.choice(['dog', 'cat', 'other'], N, p=[.52, .40, .08])

df = pd.DataFrame(dict(goal_usd=goal.round(2), duration_days=duration, photos=photos,
    story_words=story_words, updates_per_week=updates, followers=followers,
    past_campaigns=past_n, past_success_rate=past_rate.round(3), urgency=urgency,
    has_video=has_video.astype(int), share_channels=channels,
    matching_sponsor=matching.astype(int), weekend_launch=weekend.astype(int),
    need_type=need, species=species))
df.head()""")

md("""## Feature encoding (identical in Python and in the browser app)
18 features, all cheap transforms. The same function ships in `app.js`, so the demo the
judges test runs exactly this model.""")

code("""FEATURES = ['log_goal','duration','photos','story','updates','log_followers',
 'past_rate','past_n','urgency','has_video','channels','matching','weekend',
 'need_vet','need_rescue','need_shelter','species_cat','species_other']

def encode(d):
    X = np.column_stack([
        np.log(d.goal_usd / 500.0),
        d.duration_days / 30.0,
        np.minimum(d.photos, 6) / 6.0,
        np.minimum(d.story_words, 600) / 300.0,
        np.minimum(d.updates_per_week, 3) / 3.0,
        np.log1p(d.followers) / 9.21,
        d.past_success_rate,
        np.minimum(d.past_campaigns, 20) / 20.0,
        d.urgency / 3.0,
        d.has_video,
        d.share_channels / 4.0,
        d.matching_sponsor,
        d.weekend_launch,
        (d.need_type == 'vet').astype(float),
        (d.need_type == 'rescue').astype(float),
        (d.need_type == 'shelter').astype(float),
        (d.species == 'cat').astype(float),
        (d.species == 'other').astype(float),
    ])
    return X

X = encode(df)
print(X.shape, FEATURES)""")

md("""## Outcome generation
Latent log-odds with plausible effect sizes plus noise; label = Bernoulli draw.
Raised fraction is a noisy function of the same latent score. This is the ground truth
the model must recover — effect sizes are assumptions, stated here so judges can audit them.""")

code("""TRUE_W = np.array([-1.15, 0.25, 0.85, 0.35, 0.80, 1.05, 0.90, 0.30, 0.45,
                   0.40, 0.55, 0.95, 0.10, 0.30, 0.15, -0.20, -0.10, -0.25])
logit = -2.45 + X @ TRUE_W + rng.normal(0, 0.55, N)      # unobserved campaign quality
p_true = 1 / (1 + np.exp(-logit))
df['reached_goal'] = (rng.random(N) < p_true).astype(int)
df['raised_ratio'] = np.clip(0.15 + 0.95 * p_true + rng.normal(0, 0.22, N), 0, 1.6).round(3)
print('base rate reached_goal:', round(df.reached_goal.mean(), 3))
df.groupby('need_type').reached_goal.agg(['mean', 'count']).round(3)""")

md("""## Train / test split and models
Logistic regression by full-batch gradient descent (numpy only, so the notebook runs
anywhere, including Kaggle, with zero extra installs) and closed-form ridge regression
for the raised fraction. Baselines: majority class and a hand heuristic
(small goal + many followers).""")

code("""idx = rng.permutation(N)
test_idx, train_idx = idx[:1200], idx[1200:]
Xtr, Xte = X[train_idx], X[test_idx]
ytr, yte = df.reached_goal.values[train_idx], df.reached_goal.values[test_idx]
rtr, rte = df.raised_ratio.values[train_idx], df.raised_ratio.values[test_idx]

mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
Ztr, Zte = (Xtr - mu) / sd, (Xte - mu) / sd

def fit_logistic(Z, y, l2=1.0, lr=0.35, epochs=2500):
    w, b = np.zeros(Z.shape[1]), 0.0
    for _ in range(epochs):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        g = p - y
        w -= lr * (Z.T @ g / len(y) + l2 * w / len(y))
        b -= lr * g.mean()
    return w, b

w, b = fit_logistic(Ztr, ytr)
p_te = 1 / (1 + np.exp(-(Zte @ w + b)))

# ridge for raised_ratio
lam = 8.0
A = Ztr.T @ Ztr + lam * np.eye(Ztr.shape[1])
wr = np.linalg.solve(A, Ztr.T @ (rtr - rtr.mean()))
ratio_te = np.clip(rtr.mean() + Zte @ wr, 0, 1.6)
print('trained. intercept', round(float(b), 3))""")

code("""def auc(y, p):
    order = np.argsort(p); ranks = np.empty(len(p)); ranks[order] = np.arange(1, len(p) + 1)
    # average ranks for ties
    s = pd.Series(p); ranks = s.rank().values
    pos, neg = y.sum(), len(y) - y.sum()
    return (ranks[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg)

def metrics(y, p):
    eps = 1e-9
    return dict(AUC=round(float(auc(y, p)), 4),
                logloss=round(float(-np.mean(y*np.log(p+eps) + (1-y)*np.log(1-p+eps))), 4),
                Brier=round(float(np.mean((p - y) ** 2)), 4),
                accuracy=round(float(np.mean((p >= .5) == y)), 4))

base_p = np.full_like(p_te, ytr.mean(), dtype=float)
heur = 1 / (1 + np.exp(-(-0.8 * Xte[:, 0] + 1.6 * Xte[:, 5] - 0.4)))  # small goal + audience
print('majority/base-rate :', metrics(yte, base_p))
print('hand heuristic     :', metrics(yte, heur))
print('logistic (ours)    :', metrics(yte, p_te))
print('raised_ratio MAE   :', round(float(np.mean(np.abs(ratio_te - rte))), 4),
      ' vs mean-baseline', round(float(np.mean(np.abs(rtr.mean() - rte))), 4))""")

md("""## Calibration and error analysis
A fundraising coach that over-promises is worse than useless, so calibration matters as
much as ranking. Slices check the model does not systematically mislead small shelters.""")

code("""cal = pd.DataFrame({'p': p_te, 'y': yte})
cal['bin'] = pd.cut(cal.p, [0, .2, .4, .6, .8, 1.0])
print(cal.groupby('bin', observed=True).agg(predicted=('p', 'mean'), actual=('y', 'mean'), n=('y', 'size')).round(3))

te = df.iloc[test_idx].copy(); te['p'] = p_te
for col in ['need_type', 'species']:
    print('\\n', col)
    print(te.groupby(col).apply(lambda g: pd.Series({'n': len(g), 'AUC': round(auc(g.reached_goal.values, g.p.values), 3),
          'pred': round(g.p.mean(), 3), 'actual': round(g.reached_goal.mean(), 3)})))
small = te[te.followers < 500]; big = te[te.followers >= 5000]
print('\\nsmall audience (<500 followers): n', len(small), 'pred', round(small.p.mean(), 3), 'actual', round(small.reached_goal.mean(), 3))
print('large audience (>=5000):        n', len(big), 'pred', round(big.p.mean(), 3), 'actual', round(big.reached_goal.mean(), 3))""")

md("""## What the model learned vs the assumed truth
Recovered standardized coefficients should track the generative weights (sign and rough
ordering). If they did not, the pipeline would be broken.""")

code("""coef = pd.DataFrame({'feature': FEATURES, 'coef_std': w.round(3), 'true_w': TRUE_W})
print(coef.sort_values('coef_std', ascending=False).to_string(index=False))""")

md("""## Counterfactual recommendations (the product's core)
For a draft campaign, try each feasible fix, re-score, and rank by predicted gain.
This is what the app shows the shelter — advice priced in probability points.""")

code("""def predict_one(row):
    x = encode(pd.DataFrame([row]))[0]
    z = (x - mu) / sd
    p = 1 / (1 + np.exp(-(z @ w + b)))
    ratio = float(np.clip(rtr.mean() + z @ wr, 0, 1.6))
    return float(p), ratio

draft = dict(goal_usd=1800, duration_days=30, photos=2, story_words=120,
             updates_per_week=0.5, followers=650, past_campaigns=2,
             past_success_rate=0.4, urgency=2, has_video=0, share_channels=1,
             matching_sponsor=0, weekend_launch=0, need_type='vet', species='dog')
p0, r0 = predict_one(draft)
print(f'draft campaign: P(reach goal)={p0:.1%}, expected raised ratio={r0:.2f}')

fixes = {
 'Add 4 more photos':        {'photos': 6},
 'Post updates 3x/week':     {'updates_per_week': 3},
 'Add a short video':        {'has_video': 1},
 'Share on 4 channels':      {'share_channels': 4},
 'Find a matching sponsor':  {'matching_sponsor': 1},
 'Lower goal to $900':       {'goal_usd': 900},
 'Write a fuller story':     {'story_words': 450},
}
for name, change in sorted(fixes.items(), key=lambda kv: -predict_one({**draft, **kv[1]})[0]):
    p1, _ = predict_one({**draft, **change})
    print(f'{name:26s} -> {p1:.1%}  (+{(p1-p0)*100:.1f} pts)')""")

md("""## Export for the browser app
Coefficients + scaler as JSON (<2 KB). The static app embeds the same numbers and scores
in <1 ms per campaign on the client — inference cost is literally zero.""")

code("""model = {
 'features': FEATURES,
 'mu': mu.round(6).tolist(), 'sd': sd.round(6).tolist(),
 'logistic_w': w.round(6).tolist(), 'logistic_b': round(float(b), 6),
 'ridge_w': wr.round(6).tolist(), 'ridge_mean': round(float(rtr.mean()), 6),
 'metrics_test': metrics(yte, p_te),
 'trained_on': 'synthetic campaigns, seed 42, n=6000 (see notebook)',
}
with open('model.json', 'w') as f:
    json.dump(model, f, indent=1)
print('model.json bytes:', len(json.dumps(model)))
print(model['metrics_test'])""")

md("""## Limitations (stated plainly)
1. **Synthetic training data.** Effect sizes are documented assumptions, not measurements.
   Before real deployment, retrain on consented historical campaign data from shelters and
   re-check calibration; the pipeline is built so only the data cell changes.
2. **Goodhart risk.** If shelters chase the score (e.g. inflating urgency), predictions
   degrade. The app therefore never rewards unverifiable claims in donor-facing ranking
   without a verification badge, and urgency is capped at 3 levels.
3. **Abuse.** Donor-facing ranking must filter bots/fake engagement; the demo uses
   simulated donations only and no real payment processing.
4. **Fairness.** Small-audience shelters get lower scores by construction (audience is a
   real driver). Recommendations focus on controllable levers so the tool helps, rather
   than merely ranking, small rescuers.""")

nb.cells = cells
with open('pawfund_coach.ipynb', 'w') as f:
    nbf.write(nb, f)
print('wrote pawfund_coach.ipynb with', len(cells), 'cells')
