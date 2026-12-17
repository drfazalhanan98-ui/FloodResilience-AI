# Streamlit Community Cloud Deployment and Smoke-Test Checklist

This checklist distinguishes the existence of a hosted demonstration from verification that the latest repository commit is running correctly.

## Hosted demonstration

- Application URL: https://flood-resilience-ai-v2.streamlit.app/
- Repository: `drfazalhanan98-ui/FloodResilience-AI`
- Branch: `main`
- Entry point: `app.py`

**Deployment note:** A hosted demonstration URL exists. After a repository merge, confirm that Streamlit Community Cloud has completed its deployment and is serving the latest `main` commit. A successful GitHub Actions run does not by itself prove that the hosted app has redeployed successfully.

## 1. Repository and CI readiness

- [x] Application entry point is `app.py`.
- [x] Dependencies are declared in `requirements.txt`.
- [x] Streamlit page modules are in the `pages/` directory.
- [x] Demonstration dataset is included in the repository.
- [x] Local Streamlit secrets are excluded through `.gitignore`.
- [x] GitHub Actions runs the automated Python test suite on pushes.
- [x] GitHub Actions run #92 for the RAG Foundation 1.18 merge commit completed successfully.
- [ ] Confirm Streamlit Community Cloud has deployed the latest `main` commit.

## 2. Groq credential

In the hosted app's **Settings → Secrets**, configure the user's own Groq credential:

```toml
GROQ_API_KEY = "your-own-Groq-API-key"
```

- Never place the real key in source code, README files, screenshots, chat messages, or Git commits.
- The dashboard and non-AI analytical pages should remain usable without this secret; AI generation requires a valid key.
- Do not expose credentials in the interface or application logs.

## 3. Post-deployment smoke test

After confirming the latest deployment, verify each item in the live application:

- [ ] Executive Dashboard loads.
- [ ] All five page modules appear in navigation and load.
- [ ] Simulated-data notice is visible.
- [ ] Risk Assessment district and community filters work.
- [ ] Data Explorer district and text filters work.
- [ ] General AI planning mode returns an advisory response with a valid Groq key.
- [ ] General AI planning mode displays a clear error if the key is missing or the service is unavailable.
- [ ] Evidence-grounded mode clearly reports that no approved knowledge index is available until an eligible corpus and index are configured.
- [ ] No API key or other secret appears in the interface or application logs.

## 4. Demonstration limitations to disclose

- The included community records are simulated sample data, not verified KP statistics.
- The sample covers only the districts represented in the CSV.
- Prototype screening weights and thresholds are provisional and are not a validated risk index.
- The repository currently has no approved source corpus or production vector index; evidence-grounded mode is therefore not yet operational with approved sources.
- GIS boundaries, verified coordinates, live feeds, official alerts, forecasting, and operational response integrations are not implemented.
- General AI planning is not source-grounded.
- AI output is advisory and requires human review.

## Verification record

Record the date, deployed commit, tester, and result of each live smoke test before describing the hosted application as validated for demonstration.
