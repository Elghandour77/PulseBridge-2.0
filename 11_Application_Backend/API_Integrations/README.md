# API integrations: none connected

PulseBridge 2.0 connects to **no** outside service. Nothing here should be read as a working integration.

| Integration | State |
|---|---|
| Wearables (HealthKit, Health Connect, Fitbit Web API, WHOOP) | Not built. They need real accounts and credentials, and some need Apple hardware (decision D6). |
| Fitbit data | Only a public sample export (Zenodo 53894) loaded from files into Bronze, as an engineering test of the device-data path. Never linked to NHANES people. |
| Lab report upload / OCR | Not built |
| USDA FoodData Central | Used as downloaded files (SR Legacy, CC0), not through the online API |

The app's own API is documented in `../APP_2_SPEC.md` and served at `/api/docs` when the app runs.
