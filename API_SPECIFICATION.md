# API specification

Generated from the FastAPI app (`11_Application_Backend/Backend/app.py`) by `15_Reproducibility_And_Documentation/Reproduction_Scripts/make_api_spec.py`. The machine-readable form is `11_Application_Backend/Backend/openapi.json`; the live docs are at `/api/docs` when the app runs. What each endpoint returns is described in `11_Application_Backend/APP_2_SPEC.md`.

**Scope.** Local only (127.0.0.1), no authentication, nothing stored. Input outside the ranges below is refused with HTTP 422; the API tests check this (`11_Application_Backend/Tests/test_api.py`). Unknown names in `labs` or `told` are refused with 422; a lab value outside its plausible range in `meta.measure` gives an abstaining trust state, not an error.

## Endpoints

| Method | Path | Request body | Responses |
|---|---|---|---|
| GET | `/api/health` | — | 200 |
| GET | `/api/meta` | — | 200 |
| POST | `/api/assess` | Person | 200, 422 |
| GET | `/api/study-a` | — | 200 |
| GET | `/api/trust-report` | — | 200 |
| GET | `/api/food/dishes` | — | 200 |
| POST | `/api/food/plan` | FoodRequest | 200, 422 |
| POST | `/api/food/why` | FoodRequest | 200, 422 |
| GET | `/api/food/report` | — | 200 |
| GET | `/` | — | 200 |

## `Person` (body of `POST /api/assess`)

| Field | Type | Required | Range | Default |
|---|---|---|---|---|
| `age` | number | yes | ≥ 0, ≤ 130 |  |
| `sex` | string (male, female) | yes |  |  |
| `weight_kg` | number or null | no | ≤ 1000, > 0 |  |
| `height_cm` | number or null | no | ≤ 300, > 0 |  |
| `bmi` | number or null | no | ≥ 0, ≤ 1000 |  |
| `waist_cm` | number or null | no | ≥ 0, ≤ 10000 |  |
| `labs` | object | no |  |  |
| `told` | object | no |  |  |
| `block` | string (M1) | no |  | M1 |
| `include_research_outcomes` | boolean | no |  | False |

## `FoodRequest` (body of `POST /api/food/plan` and `POST /api/food/why`)

| Field | Type | Required | Range | Default |
|---|---|---|---|---|
| `age` | integer | yes | ≥ 20, ≤ 79 |  |
| `sex` | string (male, female) | yes |  |  |
| `weight_kg` | number | yes | ≥ 25, ≤ 300 |  |
| `height_cm` | number | yes | ≥ 120, ≤ 230 |  |
| `steps` | number | yes | ≥ 0, ≤ 60000 |  |
| `allergies` | list of one of gluten, milk, egg, fish, sesame, tree_nut, g6pd | no |  |  |
| `vegetarian` | boolean | no |  | False |
| `likes` | list of string | no |  |  |
| `dislikes` | list of string | no |  |  |

A dish id in `likes` or `dislikes` that is not in the dish table is refused with 422.
