# Apollo Healthcare Dashboard

The Streamlit dashboard follows the analysis and metric definitions in `analysis_final.ipynb` while retaining the existing dark navy, teal, blue and coral theme.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Rebuild the cleaned data

The supplied `apollo_clean.pkl` is already built. If you replace either source CSV, regenerate it with:

```bash
python build_data.py
```

`build_data.py` applies the notebook's missing-value replacements and joins the doctor dimension to appointments. It writes the dictionary structure expected by `app.py`.

## Notebook alignment

- No-show analyses exclude `Scheduled` appointments and use the mean of `no_show_flag`.
- Completed-only analyses include satisfaction, age distributions for the three selected specialties, financial revenue, utilisation, waiting time and consultation duration.
- Lost revenue is estimated from each No-Show appointment's `consultation_fee` after `discount_pct`.
- Gross revenue analysis uses `actual_fee_charged`; `revenue_realized` is shown only as a comparison KPI.
- Reminder reduction is calculated relative to the `No Reminder` baseline.
- Membership attendance uses `membership_type`; first-time vs repeat attendance uses `is_first_visit` and displays the notebook's data limitation.
- Doctor experience analysis includes correlations with standard fees and actual fees charged, plus standard fee by experience band.

The sidebar filters apply to all dashboard analyses. Therefore, dashboard totals match the notebook when all years, cities, specialties and appointment statuses are selected.
# APOLLO_HOSPITAL_PROJECT
# APOLLO_HOSPITAL_PROJECT
# APOLLO_HOSPITAL_PROJECT
