# Security and privacy

The full assessment, with where each answer was checked, is `14_Research_Protocol_And_Ethics/Privacy_Assessment/README.md`. In short:

| Area | State |
|---|---|
| Data stored by the app | None. No database writes, files or logs of user input |
| Network | Listens on 127.0.0.1 only; no outside service, font or script |
| Accounts and authentication | None, so the app must not be exposed to a network as it is |
| Secrets | None in code; SQL Server uses Windows authentication |
| Research data | Public-use, de-identified; no re-identification attempted (NCHS terms) |
| Data in git | Raw files, exports, cached models and built manuscripts are excluded by `.gitignore`; only manifests and hashes are tracked |
| Student personal data | Only in `team/PulseBridge_Students.xlsx` outside the repository |
| Input validation | Ranges enforced by the API (HTTP 422); unknown fields refused (`API_SPECIFICATION.md`) |

Before any network deployment: HTTPS, accounts, rate limits, a security review, and a clinician's review of the medical wording.
