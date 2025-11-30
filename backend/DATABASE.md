# Database Schema Documentation

## Overview

The Lab Test Interpreter uses PostgreSQL as its database with SQLAlchemy as the ORM and Alembic for migrations.

## Database Tables

### tests
Stores medical test definitions.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `name` (VARCHAR(255), NOT NULL): Full test name
- `short_name` (VARCHAR(50)): Abbreviated test name
- `description` (TEXT): What the test measures
- `body_system` (VARCHAR(100)): Body system category
- `notes_general` (TEXT): General notes about the test
- `is_popular` (BOOLEAN): Flag for popular tests
- `created_at` (TIMESTAMP): Creation timestamp
- `updated_at` (TIMESTAMP): Last update timestamp

**Indexes:**
- `idx_test_name` on `name` for search optimization

### units
Stores measurement units and conversion factors.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `name` (VARCHAR(100), NOT NULL): Unit name
- `symbol` (VARCHAR(20), NOT NULL): Unit symbol (e.g., "mg/dL")
- `conversion_factor_to_base` (DECIMAL(20,10), NOT NULL): Conversion factor to base unit
- `created_at` (TIMESTAMP): Creation timestamp

### test_units
Junction table linking tests to their valid units.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `test_id` (INTEGER, FK → tests.id, NOT NULL): Reference to test
- `unit_id` (INTEGER, FK → units.id, NOT NULL): Reference to unit
- `is_base_unit` (BOOLEAN): Flag indicating if this is the base unit for the test

**Constraints:**
- UNIQUE constraint on (test_id, unit_id)
- CASCADE delete on foreign keys

### reference_ranges
Stores reference ranges for test values.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `test_id` (INTEGER, FK → tests.id, NOT NULL): Reference to test
- `unit_id` (INTEGER, FK → units.id, NOT NULL): Reference to unit
- `min_value` (DECIMAL(20,6)): Minimum value of range
- `max_value` (DECIMAL(20,6)): Maximum value of range
- `population_tag` (VARCHAR(100), NOT NULL): Population category (e.g., "adult_general")
- `source_reference` (TEXT): Citation for the reference range
- `created_at` (TIMESTAMP): Creation timestamp
- `updated_at` (TIMESTAMP): Last update timestamp

**Constraints:**
- CASCADE delete on foreign keys

### interpretation_texts
Stores educational interpretation text for test results.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `test_id` (INTEGER, FK → tests.id, NOT NULL): Reference to test
- `category` (VARCHAR(20), NOT NULL): Category: 'low', 'normal', or 'high'
- `summary` (TEXT, NOT NULL): Brief interpretation summary
- `detailed_text` (TEXT): Detailed interpretation
- `severity_flag` (VARCHAR(20)): Severity: 'info', 'warn', or 'critical_seek_help'
- `created_at` (TIMESTAMP): Creation timestamp
- `updated_at` (TIMESTAMP): Last update timestamp

**Constraints:**
- CHECK constraint: category IN ('low', 'normal', 'high')
- CHECK constraint: severity_flag IS NULL OR severity_flag IN ('info', 'warn', 'critical_seek_help')
- CASCADE delete on foreign keys

### test_aliases
Stores alternative names and abbreviations for tests.

**Columns:**
- `id` (INTEGER, PK): Primary key
- `test_id` (INTEGER, FK → tests.id, NOT NULL): Reference to test
- `alias` (VARCHAR(100), NOT NULL, UNIQUE): Alternative name or abbreviation

**Indexes:**
- `idx_test_alias` on `alias` for search optimization

**Constraints:**
- UNIQUE constraint on alias
- CASCADE delete on foreign key

## Database Migrations

### Running Migrations

To apply all pending migrations:
```bash
cd backend
alembic upgrade head
```

To downgrade one migration:
```bash
alembic downgrade -1
```

To view migration history:
```bash
alembic history
```

To view current migration version:
```bash
alembic current
```

### Creating New Migrations

To auto-generate a migration based on model changes:
```bash
alembic revision --autogenerate -m "description of changes"
```

To create an empty migration:
```bash
alembic revision -m "description of changes"
```

## Environment Configuration

Set the `DATABASE_URL` environment variable to override the default connection:

```bash
export DATABASE_URL="postgresql://user:password@host:port/database"
```

Default: `postgresql://labuser:labpass@localhost:5432/labtest`

## Initial Data Loading

After running migrations, load initial data using:
```bash
python scripts/load_initial_data.py
```

This will populate the database with:
- Common medical tests
- Standard measurement units
- Reference ranges from ABIM/ACCP sources
- Educational interpretation texts
- Test aliases for search

## Search Optimization

The schema includes indexes on:
- `tests.name` - for test name search
- `test_aliases.alias` - for alias search

These indexes support the case-insensitive substring search functionality required by the application.
