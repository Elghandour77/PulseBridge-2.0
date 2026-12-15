# PulseBridge App 2.0: spec (M7)

**Goal:** a local app, Arabic right-to-left first with English as the second language. It is wired to the real 2.0 results and does not fake any integration:

| Part | What it uses |
|---|---|
| Check-up screen | The S1 trust engine (M5) on the Study A model M1 (M4) |
| Study screen | The locked Study A results, read from `Results/study_a/` |
| Trust screen | The locked trust-layer results, read from `Results/trust/` |
| Food screen | The S2 meal planner (M6, `Nutrition_Engine/`), with limits from pb2_h and the locked test report from `Results/nutrition/`. Wired on 2026-12-15; before M6 it showed a plain "not built yet" notice. |

## Architecture

```
Frontend/ (static HTML + CSS + JS, no build step, no CDN, no web fonts downloaded)
     │  fetch /api/...
Backend/app.py (FastAPI, local only: 127.0.0.1)
     │
Clinical_Engine/trust_engine.py  ← rules: pb2_h (meta.measure, gold.dim_level),
                                   or Backend/rules_snapshot.json when SQL Server is off
     │
05_Flatten_Gold_Dataset/Final_Datasets/study_a_2013_2014.csv (training snapshot, SHA-256 checked)
```

- **Model cache.** The fitted engine is cached in `Backend/.cache/`, which is outside git. The cache key is the training snapshot SHA-256 plus the protocol commit. A cold start fits the model again, which takes about 1 minute.
- **Rules snapshot.** `Backend/rules_snapshot.json` is written by `Backend/export_rules.py` from pb2_h. It contains warehouse metadata only, with no person data.

## API

| Method | Path | What it returns |
|---|---|---|
| GET | `/api/health` | Engine ready, rules source (database or snapshot), training snapshot hash |
| GET | `/api/meta` | Outcomes, states, input ranges (`meta.measure`), guideline levels (`gold.dim_level`) |
| POST | `/api/assess` | The trust-layer result for one person; details below |
| GET | `/api/study-a` | H1/H2 from `RESULTS_LOCK`, plus the per-outcome ΔAUC and test AUCs from `contrasts.csv` / `metrics.csv` |
| GET | `/api/trust-report` | Targets and per-fault rates from the trust `RESULTS_LOCK` and `summary.csv`, plus accuracy by state |
| GET | `/api/food/dishes` | The 24 dishes with every recipe line (source text, SR food, grams or the rule that left it out) and the daily limits |
| POST | `/api/food/plan` | A 7-day plan for one person (age, sex, weight, height, steps, allergies, vegetarian, likes, dislikes), its energy target, day totals and the independent check; or a plain "no plan" status |
| POST | `/api/food/why` | For a person with no plan: which single hard constraint, if dropped, would allow one |
| GET | `/api/food/report` | The locked 300-profile constraint-test report (`Results/nutrition/RESULTS_LOCK`) |

**`POST /api/assess` in detail.** It takes age, sex, weight and height (or BMI), waist, and optional labs and self-reports. It returns, for each outcome, the state, the reasons, the risk and its interval, and the provenance. It also returns the guideline category of every lab supplied.

## Product decisions

1. **Model block: M1 only** (age, sex, BMI, waist).
   - Study A found no confirmed gain from the 24-h rhythm.
   - A phone user does not have NHANES-style minute data.
   - The API still accepts M3 inputs.
2. **The death model is not shown to users.** "Death by 2019" is a research outcome. Showing a death probability to a person without a clinician is not responsible. It stays on the Study screen as a research result only.
3. **A risk is shown only for `SUPPORTED` and `SUPPORTED_WITH_UNCERTAINTY`.** For the other four states the screen shows the reason and what to do; it never shows a number.
4. **Every state is shown with an icon, words and colour together**, never colour alone. Every output says that it is not a diagnosis.
5. **Privacy.** Nothing a user types is stored or logged. There is no account, and no network call leaves the machine.

## Done when

- [ ] The API tests pass: every state can be reached through the API, and bad input gets a 422.
- [ ] The app runs locally, and Arabic right-to-left is checked in the browser on both desktop and mobile widths.
- [ ] The language toggle switches the whole page between Arabic (right-to-left) and English (left-to-right).
