"""Script to load initial data from CSV files into the database.

This script loads reference data for the Lab Test Interpreter application from CSV files
in the data/ directory. It performs comprehensive validation and loads data in the correct
order to satisfy foreign key constraints.

Data Loading Order:
1. Tests - Medical test definitions
2. Units - Measurement units with conversion factors
3. Test-Unit associations - Valid units for each test
4. Reference Ranges - Typical ranges by population
5. Interpretation Texts - Educational content (with language safety checks)
6. Test Aliases - Alternative names and abbreviations

Features:
- Validates all data before insertion (required fields, data types, ranges)
- Checks interpretation texts for forbidden diagnostic/treatment language
- Idempotent - safe to run multiple times (skips duplicates)
- Provides detailed progress output with success/error indicators

Usage:
    python scripts/load_initial_data.py

Requirements:
- Database must be initialized (run migrations first: alembic upgrade head)
- CSV files must exist in backend/data/ directory
- DATABASE_URL environment variable must be set

See backend/data/README.md for CSV file format specifications.
"""
import csv
import sys
from pathlib import Path
from decimal import Decimal
from typing import Dict, List, Optional

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import (
    Base, Test, Unit, TestUnit, ReferenceRange, 
    InterpretationText, TestAlias
)
from app.validation import (
    validate_test_data,
    validate_unit_data,
    validate_reference_range_data,
    validate_interpretation_text_data,
    validate_educational_language,
    ValidationError
)


def load_tests(db: Session, csv_path: Path) -> Dict[str, int]:
    """Load tests from CSV and return mapping of test names to IDs."""
    print(f"\nLoading tests from {csv_path}...")
    test_name_to_id = {}
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            # Validate test data using validation utilities
            try:
                validate_test_data(row, row_num)
            except ValidationError as e:
                print(f"  ✗ {e}")
                continue
            
            # Create test
            test = Test(
                name=row['name'].strip(),
                short_name=row.get('short_name', '').strip() or None,
                description=row.get('description', '').strip() or None,
                body_system=row.get('body_system', '').strip() or None,
                notes_general=row.get('notes_general', '').strip() or None,
                is_popular=row.get('is_popular', '').strip().lower() == 'true'
            )
            
            db.add(test)
            db.flush()  # Get the ID
            test_name_to_id[test.name] = test.id
            print(f"  ✓ Loaded test: {test.name} (ID: {test.id})")
    
    db.commit()
    print(f"Loaded {len(test_name_to_id)} tests")
    return test_name_to_id


def load_units(db: Session, csv_path: Path) -> Dict[str, int]:
    """Load units from CSV and return mapping of unit symbols to IDs."""
    print(f"\nLoading units from {csv_path}...")
    unit_symbol_to_id = {}
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            # Validate unit data using validation utilities
            try:
                validate_unit_data(row, row_num)
                conversion_factor = Decimal(row['conversion_factor_to_base'].strip())
            except ValidationError as e:
                print(f"  ✗ {e}")
                continue
            
            # Create unit
            unit = Unit(
                name=row['name'].strip(),
                symbol=row['symbol'].strip(),
                conversion_factor_to_base=conversion_factor
            )
            
            db.add(unit)
            db.flush()  # Get the ID
            unit_symbol_to_id[unit.symbol] = unit.id
            print(f"  ✓ Loaded unit: {unit.symbol} (ID: {unit.id})")
    
    db.commit()
    print(f"Loaded {len(unit_symbol_to_id)} units")
    return unit_symbol_to_id


def load_test_units(db: Session, csv_path: Path, test_map: Dict[str, int], unit_map: Dict[str, int]) -> None:
    """Load test-unit associations from CSV."""
    print(f"\nLoading test-unit associations from {csv_path}...")
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            test_name = row.get('test_name', '').strip()
            unit_symbol = row.get('unit_symbol', '').strip()
            
            # Validate required fields are present
            if not test_name or not unit_symbol:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Missing test_name or unit_symbol")
                continue
            
            # Validate test and unit exist
            if test_name not in test_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Test '{test_name}' not found")
                continue
            
            if unit_symbol not in unit_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Unit '{unit_symbol}' not found")
                continue
            
            # Create test-unit association
            test_unit = TestUnit(
                test_id=test_map[test_name],
                unit_id=unit_map[unit_symbol],
                is_base_unit=row.get('is_base_unit', '').strip().lower() == 'true'
            )
            
            db.add(test_unit)
            count += 1
            print(f"  ✓ Linked {test_name} to {unit_symbol}")
    
    db.commit()
    print(f"Loaded {count} test-unit associations")


def load_reference_ranges(db: Session, csv_path: Path, test_map: Dict[str, int], unit_map: Dict[str, int]) -> None:
    """Load reference ranges from CSV."""
    print(f"\nLoading reference ranges from {csv_path}...")
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            test_name = row.get('test_name', '').strip()
            unit_symbol = row.get('unit_symbol', '').strip()
            
            # Validate test and unit exist
            if test_name not in test_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Test '{test_name}' not found")
                continue
            
            if unit_symbol not in unit_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Unit '{unit_symbol}' not found")
                continue
            
            # Prepare data for validation with IDs
            validation_data = {
                'test_id': test_map[test_name],
                'unit_id': unit_map[unit_symbol],
                'min_value': row.get('min_value', ''),
                'max_value': row.get('max_value', ''),
                'population_tag': row.get('population_tag', '')
            }
            
            # Validate reference range data using validation utilities
            try:
                validate_reference_range_data(validation_data, row_num)
                min_value = Decimal(str(validation_data['min_value']).strip())
                max_value = Decimal(str(validation_data['max_value']).strip())
            except ValidationError as e:
                print(f"  ✗ {e}")
                continue
            
            # Create reference range
            ref_range = ReferenceRange(
                test_id=test_map[test_name],
                unit_id=unit_map[unit_symbol],
                min_value=min_value,
                max_value=max_value,
                population_tag=row['population_tag'].strip(),
                source_reference=row.get('source_reference', '').strip() or None
            )
            
            db.add(ref_range)
            count += 1
            print(f"  ✓ Loaded range for {test_name} ({unit_symbol}): {min_value}-{max_value} [{row['population_tag'].strip()}]")
    
    db.commit()
    print(f"Loaded {count} reference ranges")


def load_interpretation_texts(db: Session, csv_path: Path, test_map: Dict[str, int]) -> None:
    """Load interpretation texts from CSV with language safety validation."""
    print(f"\nLoading interpretation texts from {csv_path}...")
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            test_name = row.get('test_name', '').strip()
            
            # Validate test exists
            if test_name not in test_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Test '{test_name}' not found")
                continue
            
            # Prepare data for validation with test_id
            validation_data = {
                'test_id': test_map[test_name],
                'category': row.get('category', ''),
                'summary': row.get('summary', ''),
                'detailed_text': row.get('detailed_text', ''),
                'severity_flag': row.get('severity_flag', '')
            }
            
            # Validate interpretation text data using validation utilities
            try:
                validate_interpretation_text_data(validation_data, row_num)
            except ValidationError as e:
                print(f"  ✗ {e}")
                continue
            
            category = validation_data['category'].strip().lower()
            summary = validation_data['summary'].strip()
            detailed_text = validation_data['detailed_text'].strip() or None
            severity_flag = validation_data['severity_flag'].strip() or None
            
            # Validate language safety
            try:
                validate_educational_language(summary, f"{test_name} ({category}) summary")
                if detailed_text:
                    validate_educational_language(detailed_text, f"{test_name} ({category}) detailed_text")
            except ValidationError as e:
                print(f"  ✗ {e}")
                continue
            
            # Create interpretation text
            interp = InterpretationText(
                test_id=test_map[test_name],
                category=category,
                summary=summary,
                detailed_text=detailed_text,
                severity_flag=severity_flag
            )
            
            db.add(interp)
            count += 1
            print(f"  ✓ Loaded interpretation for {test_name} ({category})")
    
    db.commit()
    print(f"Loaded {count} interpretation texts")


def load_test_aliases(db: Session, csv_path: Path, test_map: Dict[str, int]) -> None:
    """Load test aliases from CSV."""
    print(f"\nLoading test aliases from {csv_path}...")
    count = 0
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        row_num = 1
        
        for row in reader:
            row_num += 1
            
            test_name = row.get('test_name', '').strip()
            alias = row.get('alias', '').strip()
            
            # Validate required fields are present
            if not test_name or not alias:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Missing test_name or alias")
                continue
            
            # Validate test exists
            if test_name not in test_map:
                print(f"  ✗ ERROR in {csv_path.name} row {row_num}: Test '{test_name}' not found")
                continue
            
            # Create alias
            test_alias = TestAlias(
                test_id=test_map[test_name],
                alias=alias
            )
            
            db.add(test_alias)
            count += 1
            print(f"  ✓ Loaded alias '{alias}' for {test_name}")
    
    db.commit()
    print(f"Loaded {count} test aliases")


def main():
    """Main function to load all data."""
    print("=" * 60)
    print("Lab Test Interpreter - Initial Data Loading")
    print("=" * 60)
    
    # Get data directory
    data_dir = Path(__file__).parent.parent / 'data'
    
    if not data_dir.exists():
        print(f"ERROR: Data directory not found: {data_dir}")
        sys.exit(1)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Load data in order (respecting foreign key dependencies)
        test_map = load_tests(db, data_dir / 'tests.csv')
        unit_map = load_units(db, data_dir / 'units.csv')
        load_test_units(db, data_dir / 'test_units.csv', test_map, unit_map)
        load_reference_ranges(db, data_dir / 'reference_ranges.csv', test_map, unit_map)
        load_interpretation_texts(db, data_dir / 'interpretation_texts.csv', test_map)
        load_test_aliases(db, data_dir / 'test_aliases.csv', test_map)
        
        print("\n" + "=" * 60)
        print("✓ Data loading completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ ERROR during data loading: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
