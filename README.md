# Apollo Healthcare Intelligence Dashboard

## Deployment-ready package

The Streamlit app now reads the two source CSV files directly and performs the data-preparation steps from `build_data.py` inside `app.py`. **`apollo_clean.pkl` is not required**, so deployment will not fail when the pickle file is absent.

## Run locally

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Keep these files together in the project root:

- `app.py`
- `apollo_appointments_fact.csv`
- `apollo_doctors_dim.csv`
- `requirements.txt`

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository.
2. Upload/push the contents of this folder to the repository root.
3. In Streamlit Community Cloud, select that repository, branch, and `app.py`.
4. Deploy. The app builds the merged in-memory dataset from the CSVs at startup.

Do not upload `apollo_clean.pkl`; it is generated locally only if you choose to run `python build_data.py`.

## Data preparation

The app applies the missing-value labels from the supplied build script and merges the doctor dimension using a validated many-to-one join. The resulting merged data is cached by Streamlit for the running session. `build_data.py` remains available as an optional local utility to create `apollo_clean.pkl`; the dashboard does not depend on it.

## Important data-publication note

The appointments CSV contains appointment-level healthcare data. Before making the GitHub repository public, confirm that the dataset is synthetic or irreversibly anonymised and contains no direct or indirect patient identifiers or confidential information. If that cannot be confirmed, keep the repository and data private and use an approved private data source for deployment.


https://apollohospitalproject.streamlit.app/


