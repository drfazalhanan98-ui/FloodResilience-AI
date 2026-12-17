# Testing, Security and Deployment Plan

## Purpose
Define quality controls for the prototype and future releases.

## Test layers
### Unit tests
Test risk calculations and threshold boundaries, required-field validation, missing-value handling, geographic validation as GIS is added, aggregation rules, and report calculations.

### Integration tests
Test CSV loading, application-to-risk-engine flow, Groq configuration and error handling using mocks, AI context provenance, and export consistency.

### User acceptance tests
Confirm users can navigate the app; simulated data are labelled; scores and thresholds are understandable; missing data are not shown as zero; AI limitations are visible; and the app remains usable when Groq is unavailable.

## Minimum analytical cases
Test exact boundaries 0, 24.99, 25, 49.99, 50, 74.99, 75, and 100. Reject values outside 0–100, missing required indicators, and nonnumeric values. Confirm reproducibility and ensure aggregation discloses denominators and weights.

## AI evaluation
Test complete and incomplete profiles, conflicting values, requests for unsupported claims, prompt-injection content, requests for official warnings or evacuation instructions, invalid keys, rate limits, timeouts, and empty responses. Assess factual fidelity, uncertainty, adherence to master instructions, and human-review labels.

## Security controls
- Store GROQ_API_KEY in Streamlit secrets or a local environment variable.
- Never commit .env files, secrets, tokens, or private data.
- Restrict file types and sizes when upload features are introduced.
- Validate user-supplied data and filenames.
- Avoid logging secrets or unnecessary personal information.
- Review dependency updates and use least-privilege access.

## Local quality checks
Install dependencies with pip install -r requirements.txt. Run tests with pytest -q. Start the app with streamlit run app.py.

## GitHub Actions
The repository workflow runs tests on pushes and pull requests to main. A release is not considered tested until the workflow completes successfully. Investigate failures rather than bypassing them.

## Streamlit Community Cloud deployment
1. Connect the GitHub repository to Streamlit Community Cloud.
2. Select main as the branch and app.py as the entry point.
3. Add GROQ_API_KEY in the app Secrets settings.
4. Deploy and inspect logs.
5. Confirm dashboard functionality and AI functionality separately.
6. Test desktop and mobile layouts.

## Release checklist
- Automated tests pass.
- Dependencies install cleanly.
- No credentials are committed.
- Sample data are labelled simulated.
- Formula and provisional thresholds are disclosed.
- Missing data are handled safely.
- AI limitations and human-review notices are visible.
- No unsupported forecasting or warning claims appear.
- Deployment smoke test succeeds.
- README and project status are current.

## Rollback
Retain known-good commits. If deployment introduces a critical defect, revert to the last verified commit and redeploy. Keep the prior MVP repository separate as a fallback.
