# Database Migration Guide

## Prerequisites

Ensure you have:
1. PostgreSQL running (via Docker Compose or locally)
2. Python environment with dependencies installed (`pip install -r requirements.txt`)
3. DATABASE_URL environment variable set (or use default in alembic.ini)

## Quick Start

### 1. Start the Database

Using Docker Compose:
```bash
docker-compose up -d db
```

### 2. Run Migrations

Apply all migrations to create the schema:
```bash
cd backend
alembic upgrade head
```

### 3. Verify Schema

Run the verification script:
```bash
python scripts/verify_schema.py
```

### 4. Load Initial Data

Load reference data (tests, units, ranges):
```bash
python scripts/load_initial_data.py
```

## Common Migration Commands

### View Current Migration Status
```bash
alembic current
```

### View Migration History
```bash
alembic history --verbose
```

### Upgrade to Latest
```bash
alembic upgrade head
```

### Downgrade One Version
```bash
alembic downgrade -1
```

### Downgrade to Specific Version
```bash
alembic downgrade <revision_id>
```

### Downgrade All (Reset Database)
```bash
alembic downgrade base
```

## Creating New Migrations

### Auto-generate Migration from Model Changes
```bash
alembic revision --autogenerate -m "Add new column to tests table"
```

### Create Empty Migration
```bash
alembic revision -m "Add custom data migration"
```

After creating a migration, always:
1. Review the generated migration file in `alembic/versions/`
2. Test the upgrade: `alembic upgrade head`
3. Test the downgrade: `alembic downgrade -1`
4. Re-upgrade: `alembic upgrade head`

## Environment Variables

### DATABASE_URL
Override the database connection string:
```bash
export DATABASE_URL="postgresql://user:password@host:port/database"
```

### For Docker Compose
The docker-compose.yml file sets:
```
DATABASE_URL=postgresql://labuser:labpass@db:5432/labtest
```

## Troubleshooting

### "Can't locate revision identified by..."
The database alembic_version table is out of sync. Options:
1. Reset: `alembic downgrade base` then `alembic upgrade head`
2. Stamp current version: `alembic stamp head`

### "Target database is not up to date"
Run: `alembic upgrade head`

### Connection Refused
Ensure PostgreSQL is running:
```bash
docker-compose ps
# or
pg_isready -h localhost -p 5432
```

### Permission Denied
Ensure the database user has CREATE privileges:
```sql
GRANT ALL PRIVILEGES ON DATABASE labtest TO labuser;
```

## Migration File Structure

Each migration file contains:
- `revision`: Unique identifier for this migration
- `down_revision`: Previous migration (or None for first)
- `upgrade()`: Function to apply changes
- `downgrade()`: Function to revert changes

Example:
```python
def upgrade() -> None:
    op.create_table(
        'new_table',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

def downgrade() -> None:
    op.drop_table('new_table')
```

## Best Practices

1. **Always test migrations** in development before production
2. **Backup production database** before running migrations
3. **Review auto-generated migrations** - they may need manual adjustments
4. **Keep migrations small** - one logical change per migration
5. **Never edit applied migrations** - create a new migration instead
6. **Test both upgrade and downgrade** paths
7. **Document complex migrations** with comments

## Initial Schema

The initial migration (`001_initial_schema.py`) creates:
- `tests` - Medical test definitions
- `units` - Measurement units
- `test_units` - Test-unit associations
- `reference_ranges` - Reference ranges for tests
- `interpretation_texts` - Educational content
- `test_aliases` - Alternative test names

All tables include appropriate:
- Primary keys
- Foreign keys with CASCADE delete
- Indexes for search optimization
- Check constraints for data validation
- Timestamps for audit trails
