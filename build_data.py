from pathlib import Path
import pickle
import pandas as pd

BASE = Path(__file__).parent
APPOINTMENTS = BASE / "apollo_appointments_fact.csv"
DOCTORS = BASE / "apollo_doctors_dim.csv"

appointments = pd.read_csv(APPOINTMENTS)
doctors = pd.read_csv(DOCTORS)
appointments["appointment_date"] = pd.to_datetime(appointments["appointment_date"], errors="coerce")
appointments["booking_date"] = pd.to_datetime(appointments["booking_date"], errors="coerce")
doctors["experience_years"] = pd.to_numeric(doctors["experience_years"], errors="coerce")

# Match the notebook's missing-value treatment exactly.
notebook_fill_values = {
    "patient_chronic_condition": "No Condition",
    "membership_type": "Non-Member",
    "cancellation_reason": "Not Cancelled",
    "insurance_provider": "Uninsured",
}
for column, value in notebook_fill_values.items():
    if column in appointments.columns:
        appointments[column] = appointments[column].fillna(value)

# Join doctor dimension without changing appointment-level row counts.
merged = appointments.merge(
    doctors.add_prefix("doctor_"),
    left_on="doctor_id",
    right_on="doctor_doctor_id",
    how="left",
    validate="many_to_one",
).drop(columns=["doctor_doctor_id"], errors="ignore")

# Dashboard loader expects a dictionary; appointments retain the notebook's merged analysis fields.
output = {"appointments": merged, "doctors": doctors}
with open(BASE / "apollo_clean.pkl", "wb") as file:
    pickle.dump(output, file, protocol=pickle.HIGHEST_PROTOCOL)

print(f"Created apollo_clean.pkl | appointments={len(merged):,} | doctors={len(doctors):,}")
