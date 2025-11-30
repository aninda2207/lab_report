# Lab Test Interpreter - Initial Data

This directory contains CSV files with initial data for the Lab Test Interpreter application.

## Data Files

### tests.csv
Contains medical test definitions.

**Columns:**
- `name` (required): Full name of the test
- `short_name`: Common abbreviation (e.g., "GLU", "Hb")
- `description` (required): What the test measures
- `body_system`: Body system category (e.g., "Endocrine", "Hematology")
- `notes_general`: Additional notes about the test
- `is_popular`: Boolean (true/false) - whether to show on landing page

### units.csv
Contains measurement units and conversion factors.

**Columns:**
- `name` (required): Full name of the unit
- `symbol` (required): Unit symbol (e.g., "mg/dL", "mmol/L")
- `conversion_factor_to_base` (required): Conversion factor to base unit

### test_units.csv
Links tests to their valid units.

**Columns:**
- `test_name` (required): Name of the test (must match tests.csv)
- `unit_symbol` (required): Unit symbol (must match units.csv)
- `is_base_unit`: Boolean - whether this is the base unit for the test

### reference_ranges.csv
Contains reference ranges from ABIM/ACCP sources.

**Columns:**
- `test_name` (required): Name of the test
- `unit_symbol` (required): Unit symbol
- `min_value` (required): Minimum value of range
- `max_value` (required): Maximum value of range
- `population_tag` (required): Population category (e.g., "adult_general", "adult_male")
- `source_reference`: Citation for the reference range

### interpretation_texts.csv
Contains educational content for test results.

**Columns:**
- `test_name` (required): Name of the test
- `category` (required): Must be "low", "normal", or "high"
- `summary` (required): Brief interpretation text
- `detailed_text`: Detailed explanation
- `severity_flag`: Must be "info", "warn", or "critical_seek_help"

**Language Safety Rules:**
- Must NOT contain diagnostic language (e.g., "you have", "diagnosed with")
- Must NOT suggest specific treatments or medications
- Must use educational language only

### test_aliases.csv
Contains common abbreviations and alternative names for tests.

**Columns:**
- `test_name` (required): Name of the test
- `alias` (required): Alternative name or abbreviation

## Loading Data

To load the initial data into the database:

```bash
# Ensure database is running
docker-compose up -d db

# Run the loading script
python scripts/load_initial_data.py
```

Or using Docker:

```bash
docker run --rm --network lab_unit_default \
  -v $(pwd)/backend:/app -w /app \
  -e DATABASE_URL=postgresql://labuser:labpass@labtest-db:5432/labtest \
  python:3.11-slim bash -c \
  "pip install -q -r requirements.txt && python scripts/load_initial_data.py"
```

## Data Sources

Reference ranges are sourced from:
- **ABIM Laboratory Reference Ranges**: American Board of Internal Medicine standard laboratory values
- **ACCP Guidelines**: American College of Clinical Pharmacy cardiovascular guidelines

All interpretation texts are written to be educational only and avoid diagnostic or treatment language.
