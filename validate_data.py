from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "data" / "student_support_reports.csv"

REQUIRED = [
    "report_id", "age_band", "channel", "report_text",
    "repeated_contact_signal", "threat_signal", "insult_signal",
    "exclusion_signal", "rumor_signal", "image_sharing_signal",
    "impersonation_signal", "public_humiliation_signal",
    "frequency_7d", "distress_signal", "school_attendance_impact",
    "safety_concern", "support_requested", "counselor_status"
]

if not CSV.exists():
    raise SystemExit(f"Missing dataset: {CSV}")

df = pd.read_csv(CSV)
missing = [c for c in REQUIRED if c not in df.columns]
if missing:
    raise SystemExit("Missing required columns: " + ", ".join(missing))

if df["report_id"].duplicated().any():
    raise SystemExit("report_id values must be unique.")

print(f"VALID: {len(df)} rows, {len(df.columns)} columns")
print("Required schema is present.")
