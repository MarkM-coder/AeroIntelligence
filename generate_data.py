import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

random.seed(42)

PROJECT_ROOT = Path(__file__).parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "raw" / "maintenance_records.csv"

NUMBER_OF_RECORDS = 1000


# --------------------------------------------------
# 2. Reference data
# --------------------------------------------------

aircraft_ids = [
    "AC-001",
    "AC-002",
    "AC-003",
    "AC-004",
    "AC-005",
]

component_ids = [
    "ENG-001",
    "ENG-002",
    "HYD-001",
    "ELEC-001",
    "FUEL-001",
    "LAND-001",
]

defect_codes = [
    "ENG-FAULT",
    "HYD-LEAK",
    "ELEC-FAULT",
    "FUEL-FAULT",
    "LAND-GEAR",
]

technician_ids = [
    "TECH-001",
    "TECH-002",
    "TECH-003",
    "TECH-004",
]

statuses = [
    "Completed",
    "In Progress",
    "Awaiting Parts",
]


# --------------------------------------------------
# 3. Generate synthetic maintenance records
# --------------------------------------------------

records = []

start_date = date(2024, 1, 1)

for i in range(NUMBER_OF_RECORDS):
    maintenance_date = start_date + timedelta(days=random.randint(0, 900))

    record = {
        "work_order_id": f"WO-{i + 1:05d}",
        "aircraft_id": random.choice(aircraft_ids),
        "component_id": random.choice(component_ids),
        "maintenance_date": maintenance_date.isoformat(),
        "operating_hours": round(random.uniform(100, 15000), 2),
        "defect_code": random.choice(defect_codes),
        "downtime_hours": round(random.uniform(0.5, 48), 2),
        "cost_gbp": round(random.uniform(100, 25000), 2),
        "technician_id": random.choice(technician_ids),
        "status": random.choice(statuses),
    }

    records.append(record)


# --------------------------------------------------
# 4. Introduce deliberate data quality problems
# --------------------------------------------------

# Problem 1: Missing component identifier
records[10]["component_id"] = None

# Problem 2: Negative downtime
records[20]["downtime_hours"] = -5

# Problem 3: Invalid maintenance date
records[30]["maintenance_date"] = "NOT-A-REAL-DATE"

# Problem 4: Negative operating hours
records[40]["operating_hours"] = -100

# Problem 5: Negative maintenance cost
records[50]["cost_gbp"] = -500

# Problem 6: Duplicate work order
duplicate_record = records[0].copy()
records.append(duplicate_record)


# --------------------------------------------------
# 5. Create the DataFrame
# --------------------------------------------------

df = pd.DataFrame(records)


# --------------------------------------------------
# 6. Export the raw dataset
# --------------------------------------------------

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_FILE, index=False)

print("Synthetic maintenance dataset created.")
print(f"Output file: {OUTPUT_FILE}")
print(f"Total records: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print()
print("First five records:")
print(df.head())
