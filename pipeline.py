from pathlib import Path

import numpy as np
import pandas as pd

# ==================================================
# 1. CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).parent

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "maintenance_records.csv"

OUTPUT_DIRECTORY = PROJECT_ROOT / "data" / "processed"

CLEAN_OUTPUT = OUTPUT_DIRECTORY / "clean_records.csv"

QUARANTINE_OUTPUT = OUTPUT_DIRECTORY / "quarantined_records.csv"


# ==================================================
# 2. LOAD RAW DATA
# ==================================================


def load_raw_data(input_file):
    """Load the source CSV and retain source row numbers."""

    df = pd.read_csv(input_file)

    # CSV row 1 contains the column headers.
    df.insert(0, "source_row_number", range(2, len(df) + 2))

    return df


# ==================================================
# 3. VALIDATE RECORDS
# ==================================================


def validate_records(df):
    """
    Convert data types, apply validation rules,
    and separate clean and quarantined records.
    """

    df = df.copy()

    # Convert dates.
    df["maintenance_date"] = pd.to_datetime(
        df["maintenance_date"],
        errors="coerce",
    )

    # Convert numerical columns.
    numeric_columns = [
        "operating_hours",
        "downtime_hours",
        "cost_gbp",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Initialise validation errors.
    df["validation_errors"] = ""

    def add_validation_error(mask, message):
        """Append an error message to affected records."""

        existing_errors = df.loc[mask, "validation_errors"]

        df.loc[mask, "validation_errors"] = existing_errors.apply(
            lambda current: f"{current}; {message}" if current else message
        )

    # Rule 1: Work order IDs must be unique.
    duplicate_mask = df.duplicated(
        subset=["work_order_id"],
        keep="first",
    )

    add_validation_error(
        duplicate_mask,
        "duplicate_work_order_id",
    )

    # Rule 2: Component ID must be present.
    add_validation_error(
        df["component_id"].isna(),
        "missing_component_id",
    )

    # Rule 3: Maintenance date must be valid.
    add_validation_error(
        df["maintenance_date"].isna(),
        "invalid_maintenance_date",
    )

    # Rules 4-7: Validate mandatory numerical fields.
    for column in numeric_columns:
        finite_mask = np.isfinite(df[column])

        # Numerical values must be finite.
        add_validation_error(
            ~finite_mask,
            f"invalid_{column}",
        )

        # Valid numerical values cannot be negative.
        add_validation_error(
            finite_mask & (df[column] < 0),
            f"negative_{column}",
        )

    # Separate records.
    quarantine_mask = df["validation_errors"] != ""

    clean_records = df.loc[~quarantine_mask].copy()

    quarantined_records = df.loc[quarantine_mask].copy()

    clean_records = clean_records.drop(columns=["validation_errors"])

    return clean_records, quarantined_records


# ==================================================
# 4. PUBLISH DATASETS
# ==================================================


def publish_datasets(clean_records, quarantined_records):
    """Publish the clean and quarantined CSV files."""

    OUTPUT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    clean_records.to_csv(
        CLEAN_OUTPUT,
        index=False,
        date_format="%Y-%m-%d",
    )

    quarantined_records.to_csv(
        QUARANTINE_OUTPUT,
        index=False,
        date_format="%Y-%m-%d",
    )


# ==================================================
# 5. GENERATE QUALITY REPORT
# ==================================================


def generate_quality_report(
    total_records,
    clean_records,
    quarantined_records,
):
    """Print a summary of the pipeline results."""

    clean_count = len(clean_records)
    quarantine_count = len(quarantined_records)

    quality_percentage = clean_count / total_records * 100 if total_records > 0 else 0

    print("\n-----------------------------------")
    print("AEROINTELLIGENCE DATA QUALITY REPORT")
    print("-----------------------------------")

    print(f"Total source records: {total_records}")
    print(f"Clean records: {clean_count}")
    print(f"Quarantined records: {quarantine_count}")

    print(f"Data quality pass rate: {quality_percentage:.2f}%")

    if quarantine_count > 0:
        print("\nQuarantine reasons:")

        reason_counts = (
            quarantined_records["validation_errors"]
            .str.split("; ")
            .explode()
            .value_counts()
        )

        print(reason_counts)


# ==================================================
# 6. MAIN PIPELINE
# ==================================================


def main():

    print("\nSTEP 1: Reading source data")

    raw_data = load_raw_data(INPUT_FILE)

    print(f"Records received: {len(raw_data)}")

    print("\nSTEP 2: Applying data quality rules")

    clean_records, quarantined_records = validate_records(raw_data)

    print(f"Clean records: {len(clean_records)}")
    print(f"Quarantined records: {len(quarantined_records)}")

    print("\nSTEP 3: Publishing datasets")

    publish_datasets(
        clean_records,
        quarantined_records,
    )

    print(f"Clean dataset: {CLEAN_OUTPUT}")
    print(f"Quarantine dataset: {QUARANTINE_OUTPUT}")

    print("\nSTEP 4: Generating quality report")

    generate_quality_report(
        len(raw_data),
        clean_records,
        quarantined_records,
    )

    print("\nPipeline completed successfully.")


# Only execute the pipeline when this file is run directly.
if __name__ == "__main__":
    main()
