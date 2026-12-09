
# AeroIntelligence

## Project Overview

AeroIntelligence is an aviation-focused Data and AI Engineering
project designed to demonstrate the development of reproducible,
tested and maintainable data pipelines and AI-enabled applications.

The project uses synthetic aircraft maintenance data and will
progressively incorporate data engineering, machine learning,
generative AI and agentic AI capabilities.

## Current Capabilities

- Reproducible synthetic maintenance data generation.
- Data extraction, transformation and loading (ETL).
- Data type conversion and validation.
- Business and technical data quality rules.
- Duplicate work order detection.
- Invalid record quarantine.
- Data quality reporting.
- Automated unit and regression testing.
- Boundary and edge case testing.
- Static code analysis and formatting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| uv | Dependency and environment management |
| Pandas | Data processing |
| NumPy | Numerical validation |
| Pytest | Automated testing |
| Ruff | Linting and formatting |
| Git | Version control |
| GitHub | Remote source control |

## Project Structure

    AeroIntelligence/
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── tests/
    │   └── test_pipeline.py
    ├── generate_data.py
    ├── pipeline.py
    ├── main.py
    ├── pyproject.toml
    ├── uv.lock
    ├── .python-version
    ├── .gitignore
    └── README.md

## Getting Started

### Prerequisites

- Git
- uv

### Install Dependencies

    uv sync --locked

### Generate Synthetic Data

    uv run python generate_data.py

### Execute the Data Pipeline

    uv run python pipeline.py

### Run Automated Tests

    uv run pytest -v

### Run Code Quality Checks

    uv run ruff check .
    uv run ruff format --check .

## Baseline Data Quality Results

| Metric | Result |
|---|---:|
| Source records | 1,001 |
| Clean records | 995 |
| Quarantined records | 6 |
| Data quality pass rate | 99.40% |
| Automated tests passed | 37 |

## Data Governance

All maintenance data used in this project is synthetic.

Generated datasets, local virtual environments, cache files
and environment secrets are excluded from version control.

Invalid records are quarantined rather than silently discarded,
supporting investigation and auditability.

## Development Roadmap

- [x] Synthetic data generation
- [x] Data quality pipeline
- [x] Automated testing
- [x] Test-driven development
- [x] Linting and formatting configuration
- [ ] GitHub Actions continuous integration
- [ ] PostgreSQL database integration
- [ ] SQL-based data transformations
- [ ] PySpark data processing
- [ ] Feature engineering
- [ ] Predictive maintenance modelling
- [ ] Retrieval-augmented generation (RAG)
- [ ] Agentic AI
- [ ] API development
- [ ] Containerisation and deployment
- [ ] MLOps and observability
- [ ] Security and governance

## Project Status

Under active development as a Data and AI Engineering
training and portfolio project.
