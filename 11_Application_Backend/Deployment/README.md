# Deployment: local only

The app runs on one computer and listens only on `127.0.0.1` (port 8020 in development). It has not been deployed to a server, and it has no user accounts, so it must not be exposed to a network as it is.

Run it:

```powershell
cd PULSEBRIDGE_2.0
python -X utf8 -m uvicorn app:app --app-dir 11_Application_Backend/Backend --host 127.0.0.1 --port 8020
```

Then open http://127.0.0.1:8020. Full steps: `15_Reproducibility_And_Documentation/Installation_Guides/INSTALL.md`.
