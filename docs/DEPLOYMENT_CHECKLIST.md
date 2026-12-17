# Streamlit Community Cloud Deployment Checklist

This checklist prepares the FloodResilience AI v2.0 prototype for a first hosted demonstration. Passing this checklist does not mean the application has already been deployed.

## 1. Repository readiness

- [x] The application entry point is `app.py`.
- [x] Dependencies are declared in `requirements.txt`.
- [x] Streamlit page modules are in the `pages/` directory.
- [x] The demonstration dataset is included at `data/sample_communities.csv`.
- [x] Local Streamlit secrets are excluded through `.gitignore`.
- [x] GitHub Actions runs the automated test suite on pushes.
- [ ] Confirm the latest GitHub Actions run is green before deployment.

## 2. Create the hosted application

1. Sign in to Streamlit Community Cloud with the GitHub account that can access this repository.
2. Select **Create app**.
3. Choose repository: `drfazalhanan98-ui/FloodResilience-AI`.
4. Choose branch: `main`.
5. Set the main file path to: `app.py`.
6. Deploy the application.

## 3. Configure the Groq credential

In the deployed app's **Settings → Secrets**, add:

```toml
GROQ_API_KEY = "paste-your-own-Groq-API-key-here"
```

- Use the user's own key from the Groq console.
- Do not put the real key in source code, README files, screenshots, chat messages, or Git commits.
- Do not create a credential in this repository.
- The dashboard and non-AI analytical pages should remain usable without this secret; the AI Resilience Advisor requires it.

## 4. Post-deployment smoke test

After Streamlit reports that the app is running, verify:

- [ ] Executive Dashboard loads.
- [ ] All five page modules appear in navigation and load.
- [ ] The simulated-data notice is visible.
- [ ] Risk Assessment district and community filters work.
- [ ] Data Explorer district and text filters work.
- [ ] AI Resilience Advisor returns an advisory response when a valid Groq key is configured.
- [ ] AI Resilience Advisor displays a clear error if the key is missing or the service is unavailable.
- [ ] No API key or other secret appears in the interface or application logs.

## 5. Demonstration limitations to disclose

- The included records are simulated sample data, not verified KP statistics.
- The sample covers only the districts represented in the CSV.
- The prototype screening weights and thresholds are provisional.
- GIS boundaries, verified coordinates, live feeds, official alerts, forecasting, and operational response integrations are not implemented.
- AI output is advisory and requires human review.

## Deployment status

**Status: Prepared for first deployment; hosting and live post-deployment checks remain pending.**
