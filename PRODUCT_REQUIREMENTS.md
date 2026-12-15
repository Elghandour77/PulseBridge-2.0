# Product requirements

PulseBridge 2.0 is a local, Arabic-first health-data companion built on a public-data warehouse. It is a student research project, **not a medical device**: no part has been validated clinically or reviewed by a clinician.

## Users and needs

| User | Need | Met by |
|---|---|---|
| An adult in Egypt with a recent check-up | Understand what their numbers suggest, and when the app cannot tell | Check screen: S1 trust layer on the Study A model M1 |
| The same person | A week of familiar Egyptian food that keeps salt, saturated fat and fiber within guideline limits | Food screen: S2 meal planner |
| A supervisor or reviewer | See the evidence behind every number | Study and Trust screens, locked result files, this repository |

## Functional requirements and their state

| # | Requirement | State | Evidence |
|---|---|---|---|
| F1 | Risk for 7 check-up outcomes from age, sex, BMI and waist, with optional labs | Built | `Clinical_Engine/trust_engine.py`, `TEST_REPORT.md` |
| F2 | Every result carries a trust state and its reasons; no number is shown when the engine abstains | Built | S1 results: `10_ML_DL_AI_Models/Results/trust/TRUST_RESULTS.md` |
| F3 | Guideline category of every lab, with the cited source | Built | `gold.dim_level` |
| F4 | 7-day Egyptian meal plan meeting hard limits, honouring allergies, G6PD, vegetarian choice and tastes | Built; vegetarians get no plan with the current dishes | `10_ML_DL_AI_Models/Results/nutrition/NUTRITION_RESULTS.md` |
| F5 | Say plainly when no plan exists, and why | Built | `/api/food/why` |
| F6 | Arabic RTL and English LTR, light and dark, phone width | Built, checked in the browser | `11_Application_Backend/README.md` |
| F7 | Wearable connection, lab-report upload, food scanner, coach | **Not built** (product work after M8; decision D6) | `11_Application_Backend/API_Integrations/README.md` |
| F8 | User accounts, history over time | **Not built**; nothing is stored by design | `SECURITY_AND_PRIVACY.md` |

## Non-functional requirements

| # | Requirement | State |
|---|---|---|
| N1 | Runs offline on one computer | Met (127.0.0.1, no external resources) |
| N2 | Nothing typed is stored or sent | Met |
| N3 | Every number traceable to a file | Met for the paper and the results (`FINAL_DELIVERY_CHECKLIST.md`) |
| N4 | Colour never carries meaning alone | Met (icon + word + colour) |
| N5 | Tested | 84 automated tests (`TEST_REPORT.md`) |
