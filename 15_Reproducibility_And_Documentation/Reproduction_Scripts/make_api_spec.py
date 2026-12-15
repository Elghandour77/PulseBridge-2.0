"""Write API_SPECIFICATION.md and Backend/openapi.json from the FastAPI app itself (so the spec cannot drift from the code).

    python make_api_spec.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "11_Application_Backend" / "Backend"))
import app  # noqa: E402

BOUNDS = (("≥", "minimum"), ("≤", "maximum"), (">", "exclusiveMinimum"), ("<", "exclusiveMaximum"))


def rng(v):
    parts = [f"{a} {v[b]:g}" for a, b in BOUNDS if b in v]
    for x in v.get("anyOf", []):
        parts += [f"{a} {x[b]:g}" for a, b in BOUNDS if b in x]
    return ", ".join(parts)


def typ(v):
    if v.get("type") == "array":
        it = v.get("items", {})
        return "list of " + (("one of " + ", ".join(it["enum"])) if "enum" in it else it.get("type", ""))
    t = v.get("type") or " or ".join(x.get("type", "?") for x in v.get("anyOf", []))
    return t + (" (" + ", ".join(map(str, v["enum"])) + ")" if "enum" in v else "")


def fields(S, name):
    s = S[name]; req = set(s.get("required", []))
    rows = [f"| `{k}` | {typ(v)} | {'yes' if k in req else 'no'} | {rng(v)} | {v['default'] if 'default' in v else ''} |" for k, v in s["properties"].items()]
    return "\n".join(["| Field | Type | Required | Range | Default |", "|---|---|---|---|---|"] + rows)


def main():
    o = app.app.openapi()
    (ROOT / "11_Application_Backend/Backend/openapi.json").write_text(json.dumps(o, indent=1, ensure_ascii=False), encoding="utf-8")
    S = o["components"]["schemas"]
    ep = []
    for p, v in o["paths"].items():
        for m, d in v.items():
            body = d.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {}).get("$ref", "")
            ep.append(f"| {m.upper()} | `{p}` | {body.split('/')[-1] if body else '—'} | {', '.join(sorted(d.get('responses', {})))} |")
    doc = f"""# API specification

Generated from the FastAPI app (`11_Application_Backend/Backend/app.py`) by `15_Reproducibility_And_Documentation/Reproduction_Scripts/make_api_spec.py`. The machine-readable form is `11_Application_Backend/Backend/openapi.json`; the live docs are at `/api/docs` when the app runs. What each endpoint returns is described in `11_Application_Backend/APP_2_SPEC.md`.

**Scope.** Local only (127.0.0.1), no authentication, nothing stored. Input outside the ranges below is refused with HTTP 422; the API tests check this (`11_Application_Backend/Tests/test_api.py`). Unknown names in `labs` or `told` are refused with 422; a lab value outside its plausible range in `meta.measure` gives an abstaining trust state, not an error.

## Endpoints

| Method | Path | Request body | Responses |
|---|---|---|---|
{chr(10).join(ep)}

## `Person` (body of `POST /api/assess`)

{fields(S, 'Person')}

## `FoodRequest` (body of `POST /api/food/plan` and `POST /api/food/why`)

{fields(S, 'FoodRequest')}

A dish id in `likes` or `dislikes` that is not in the dish table is refused with 422.
"""
    (ROOT / "API_SPECIFICATION.md").write_text(doc, encoding="utf-8", newline="\n")
    print("API_SPECIFICATION.md:", len(ep), "endpoints")


if __name__ == "__main__":
    main()
