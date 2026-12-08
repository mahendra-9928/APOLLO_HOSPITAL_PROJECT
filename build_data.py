from pathlib import Path
import pickle
import pandas as pd

BASE = Path(__file__).parent
APPOINTMENTS = BASE / "apollo_appointments_fact.csv"
DOCTORS = BASE / "apollo_doctors_dim.csv"

appointments = pd.read_csv(APPOINTMENTS, low_memory=False)
doctors = pd.read_csv(DOCTORS, low_memory=False)
appointments["appointment_date"] = pd.to_datetime(appointments["appointment_date"], errors="coerce")
appointments["booking_date"] = pd.to_datetime(appointments["booking_date"], errors="coerce")
doctors["experience_years"] = pd.to_numeric(doctors["experience_years"], errors="coerce")

for column, value in {
    "patient_chronic_condition": "No Condition",
    "membership_type": "Non-Member",
    "cancellation_reason": "Not Cancelled",
    "insurance_provider": "Uninsured",
}.items():
    if column in appointments.columns:
        appointments[column] = appointments[column].fillna(value)

merged = appointments.merge(
    doctors.add_prefix("doctor_"),
    left_on="doctor_id",
    right_on="doctor_doctor_id",
    how="left",
    validate="many_to_one",
).drop(columns=["doctor_doctor_id"], errors="ignore")

with open(BASE / "apollo_clean.pkl", "wb") as file:
    pickle.dump({"appointments": merged, "doctors": doctors}, file, protocol=pickle.HIGHEST_PROTOCOL)
print(f"Created apollo_clean.pkl | appointments={len(merged):,} | doctors={len(doctors):,}")
