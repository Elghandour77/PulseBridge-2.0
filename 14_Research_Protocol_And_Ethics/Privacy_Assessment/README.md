# Privacy assessment

| Question | Answer, and where it was checked |
|---|---|
| What personal data does the project hold? | Public-use NHANES records (no names or addresses; id = SEQN) and the public Fitbit sample. Student contact data is kept outside the repository. |
| Does the app store what a user types? | No. `11_Application_Backend/Backend/app.py` keeps no database, file or log of requests; it says so in its header. Inputs live only in the browser page (and the language/theme choice in `localStorage`). |
| Does the app send data anywhere? | No. It listens on 127.0.0.1 only and loads no external font, script or service. The only external link is a recipe's source page, opened only when the user clicks it. |
| Are people from different datasets merged? | No. NHANES and Fitbit people are never joined; the two NHANES cycles are in separate databases. |
| Raw data in git? | No. `.gitignore` keeps raw files, data exports and built manuscripts out; only manifests and hashes are tracked. |
| Secrets in the code? | None. The database uses Windows authentication; there are no API keys. |

Open risk: if the app were ever put on a network, it would need accounts, HTTPS and a review of the medical wording first.
