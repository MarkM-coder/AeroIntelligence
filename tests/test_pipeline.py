import pandas as pd
import pytest

from pipeline import validate_records


@pytest.fixture
def valid_record():
    """Provide one valid maintenance record for testing."""

    return {
        "work_order_id": "WO-00001",
        "aircraft_id": "AC-001",
        "component_id": "ENG-001",
        "maintenance_date": "2026-01-15",
        "operating_hours": 5000,
        "defect_code": "ENG-FAULT",
        "downtime_hours": 5,
        "cost_gbp": 1500,
        "technician_id": "TECH-001",
        "status": "Completed",
    }


def run_validation(records):
    """Helper function to run validation on test records."""

    df = pd.DataFrame(records)

    return validate_records(df)


def test_valid_record_is_accepted(valid_record):

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 1
    assert len(quarantine) == 0


def test_missing_component_is_quarantined(valid_record):

    valid_record["component_id"] = None

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1

    assert "missing_component_id" in (quarantine.iloc[0]["validation_errors"])


def test_invalid_date_is_quarantined(valid_record):

    valid_record["maintenance_date"] = "NOT-A-DATE"

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1


def test_negative_operating_hours_are_quarantined(valid_record):

    valid_record["operating_hours"] = -100

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1


def test_negative_downtime_is_quarantined(valid_record):

    valid_record["downtime_hours"] = -5

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1


def test_negative_cost_is_quarantined(valid_record):

    valid_record["cost_gbp"] = -500

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1


def test_duplicate_work_order_is_quarantined(valid_record):

    duplicate = valid_record.copy()

    clean, quarantine = run_validation([valid_record, duplicate])

    assert len(clean) == 1
    assert len(quarantine) == 1

    assert "duplicate_work_order_id" in (quarantine.iloc[0]["validation_errors"])


def test_multiple_validation_errors_are_recorded(valid_record):

    valid_record["component_id"] = None
    valid_record["cost_gbp"] = -500

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1

    errors = quarantine.iloc[0]["validation_errors"]

    assert "missing_component_id" in errors
    assert "negative_cost_gbp" in errors


# ==================================================
# BOUNDARY TESTING
# ==================================================


@pytest.mark.parametrize(
    "cost, expected_clean, expected_quarantine",
    [
        (-500, 0, 1),
        (-0.01, 0, 1),
        (0, 1, 0),
        (0.01, 1, 0),
        (500, 1, 0),
    ],
)
def test_maintenance_cost_boundaries(
    valid_record,
    cost,
    expected_clean,
    expected_quarantine,
):
    valid_record["cost_gbp"] = cost

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == expected_clean
    assert len(quarantine) == expected_quarantine


# ==================================================
# EDGE CASE TESTING
# ==================================================


@pytest.mark.parametrize(
    "invalid_cost",
    [
        None,
        "",
        "unknown",
        "N/A",
        float("nan"),
        float("inf"),
    ],
    ids=[
        "missing_value",
        "empty_string",
        "unknown_text",
        "not_applicable",
        "nan_value",
        "infinite_value",
    ],
)
# ==================================================
# EDGE CASE TESTING
# ==================================================


def test_invalid_maintenance_cost_is_quarantined(
    valid_record,
    invalid_cost,
):
    valid_record["cost_gbp"] = invalid_cost

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1

    errors = quarantine.iloc[0]["validation_errors"]

    assert "invalid_cost_gbp" in errors


# ==================================================
# GENERIC NUMERICAL VALIDATION
# ==================================================


@pytest.mark.parametrize(
    "column",
    [
        "operating_hours",
        "downtime_hours",
        "cost_gbp",
    ],
)
@pytest.mark.parametrize(
    "invalid_value",
    [
        None,
        "",
        "unknown",
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
    ids=[
        "missing",
        "empty",
        "non_numeric",
        "nan",
        "positive_infinity",
        "negative_infinity",
    ],
)
def test_invalid_numeric_value_is_quarantined(
    valid_record,
    column,
    invalid_value,
):
    valid_record[column] = invalid_value

    clean, quarantine = run_validation([valid_record])

    assert len(clean) == 0
    assert len(quarantine) == 1

    errors = quarantine.iloc[0]["validation_errors"]

    assert f"invalid_{column}" in errors
