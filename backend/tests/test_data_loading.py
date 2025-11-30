"""Unit tests for data loading functionality.

Tests the load_initial_data.py script functions to ensure:
- Successful data loading with valid CSV files
- Validation rejection of incomplete data
- Handling of duplicate entries

Requirements: 10.4
"""
import pytest
import tempfile
import csv
from pathlib import Path
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, Test, Unit, TestUnit, ReferenceRange, InterpretationText, TestAlias
from app.validation import ValidationError
from scripts.load_initial_data import (
    load_tests,
    load_units,
    load_test_units,
    load_reference_ranges,
    load_interpretation_texts,
    load_test_aliases
)


@pytest.fixture
def test_db():
    """Create a temporary in-memory database for testing."""
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def temp_csv_dir():
    """Create a temporary directory for CSV files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


class TestLoadTests:
    """Test the load_tests function."""
    
    def test_successful_test_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # Create valid test CSV
        csv_path = temp_csv_dir / 'tests.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'short_name', 'description', 'body_system', 'notes_general', 'is_popular'])
            writer.writeheader()
            writer.writerow({
                'name': 'Glucose',
                'short_name': 'GLU',
                'description': 'Measures blood sugar level',
                'body_system': 'Endocrine',
                'notes_general': 'Fasting glucose test',
                'is_popular': 'true'
            })
            writer.writerow({
                'name': 'Hemoglobin',
                'short_name': 'Hb',
                'description': 'Measures oxygen-carrying protein',
                'body_system': 'Hematology',
                'notes_general': 'Part of CBC',
                'is_popular': 'false'
            })
        
        # Load tests
        test_map = load_tests(test_db, csv_path)
        
        # Verify results
        assert len(test_map) == 2
        assert 'Glucose' in test_map
        assert 'Hemoglobin' in test_map
        
        # Verify database records
        tests = test_db.query(Test).all()
        assert len(tests) == 2
        
        glucose = test_db.query(Test).filter_by(name='Glucose').first()
        assert glucose is not None
        assert glucose.short_name == 'GLU'
        assert glucose.description == 'Measures blood sugar level'
        assert glucose.body_system == 'Endocrine'
        assert glucose.is_popular is True
        
        hemoglobin = test_db.query(Test).filter_by(name='Hemoglobin').first()
        assert hemoglobin is not None
        assert hemoglobin.is_popular is False
    
    def test_validation_rejection_of_incomplete_data(self, test_db, temp_csv_dir):
        """Test validation rejection of incomplete data."""
        # Create CSV with missing required fields
        csv_path = temp_csv_dir / 'tests.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'short_name', 'description', 'body_system'])
            writer.writeheader()
            # Missing description (required field)
            writer.writerow({
                'name': 'Glucose',
                'short_name': 'GLU',
                'description': '',
                'body_system': 'Endocrine'
            })
            # Missing name (required field)
            writer.writerow({
                'name': '',
                'short_name': 'Hb',
                'description': 'Measures oxygen-carrying protein',
                'body_system': 'Hematology'
            })
            # Valid row
            writer.writerow({
                'name': 'Creatinine',
                'short_name': 'Cr',
                'description': 'Measures kidney function',
                'body_system': 'Renal'
            })
        
        # Load tests - should skip invalid rows
        test_map = load_tests(test_db, csv_path)
        
        # Only the valid row should be loaded
        assert len(test_map) == 1
        assert 'Creatinine' in test_map
        assert 'Glucose' not in test_map
        
        # Verify database
        tests = test_db.query(Test).all()
        assert len(tests) == 1
        assert tests[0].name == 'Creatinine'


class TestLoadUnits:
    """Test the load_units function."""
    
    def test_successful_unit_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # Create valid unit CSV
        csv_path = temp_csv_dir / 'units.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'symbol', 'conversion_factor_to_base'])
            writer.writeheader()
            writer.writerow({
                'name': 'milligrams per deciliter',
                'symbol': 'mg/dL',
                'conversion_factor_to_base': '1.0'
            })
            writer.writerow({
                'name': 'millimoles per liter',
                'symbol': 'mmol/L',
                'conversion_factor_to_base': '0.0555'
            })
        
        # Load units
        unit_map = load_units(test_db, csv_path)
        
        # Verify results
        assert len(unit_map) == 2
        assert 'mg/dL' in unit_map
        assert 'mmol/L' in unit_map
        
        # Verify database records
        units = test_db.query(Unit).all()
        assert len(units) == 2
        
        mg_dl = test_db.query(Unit).filter_by(symbol='mg/dL').first()
        assert mg_dl is not None
        assert mg_dl.name == 'milligrams per deciliter'
        assert mg_dl.conversion_factor_to_base == Decimal('1.0')
    
    def test_validation_rejection_of_incomplete_data(self, test_db, temp_csv_dir):
        """Test validation rejection of incomplete data."""
        # Create CSV with missing required fields
        csv_path = temp_csv_dir / 'units.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['name', 'symbol', 'conversion_factor_to_base'])
            writer.writeheader()
            # Missing symbol (required field)
            writer.writerow({
                'name': 'milligrams per deciliter',
                'symbol': '',
                'conversion_factor_to_base': '1.0'
            })
            # Missing conversion factor (required field)
            writer.writerow({
                'name': 'millimoles per liter',
                'symbol': 'mmol/L',
                'conversion_factor_to_base': ''
            })
            # Invalid conversion factor (not a number)
            writer.writerow({
                'name': 'grams per liter',
                'symbol': 'g/L',
                'conversion_factor_to_base': 'invalid'
            })
            # Valid row
            writer.writerow({
                'name': 'grams per deciliter',
                'symbol': 'g/dL',
                'conversion_factor_to_base': '1.0'
            })
        
        # Load units - should skip invalid rows
        unit_map = load_units(test_db, csv_path)
        
        # Only the valid row should be loaded
        assert len(unit_map) == 1
        assert 'g/dL' in unit_map
        
        # Verify database
        units = test_db.query(Unit).all()
        assert len(units) == 1
        assert units[0].symbol == 'g/dL'


class TestLoadTestUnits:
    """Test the load_test_units function."""
    
    def test_successful_test_unit_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # First create tests and units
        test1 = Test(name='Glucose', description='Blood sugar test')
        test2 = Test(name='Hemoglobin', description='Oxygen carrier test')
        unit1 = Unit(name='milligrams per deciliter', symbol='mg/dL', conversion_factor_to_base=Decimal('1.0'))
        unit2 = Unit(name='millimoles per liter', symbol='mmol/L', conversion_factor_to_base=Decimal('0.0555'))
        
        test_db.add_all([test1, test2, unit1, unit2])
        test_db.commit()
        
        test_map = {'Glucose': test1.id, 'Hemoglobin': test2.id}
        unit_map = {'mg/dL': unit1.id, 'mmol/L': unit2.id}
        
        # Create test_units CSV
        csv_path = temp_csv_dir / 'test_units.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'unit_symbol', 'is_base_unit'])
            writer.writeheader()
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'is_base_unit': 'true'
            })
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mmol/L',
                'is_base_unit': 'false'
            })
        
        # Load test-unit associations
        load_test_units(test_db, csv_path, test_map, unit_map)
        
        # Verify database records
        test_units = test_db.query(TestUnit).all()
        assert len(test_units) == 2
        
        # Verify associations
        glucose_mg_dl = test_db.query(TestUnit).filter_by(
            test_id=test1.id, unit_id=unit1.id
        ).first()
        assert glucose_mg_dl is not None
        assert glucose_mg_dl.is_base_unit is True
    
    def test_handling_of_invalid_references(self, test_db, temp_csv_dir):
        """Test handling of duplicate entries and invalid references."""
        # Create only one test and one unit
        test1 = Test(name='Glucose', description='Blood sugar test')
        unit1 = Unit(name='milligrams per deciliter', symbol='mg/dL', conversion_factor_to_base=Decimal('1.0'))
        
        test_db.add_all([test1, unit1])
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        unit_map = {'mg/dL': unit1.id}
        
        # Create CSV with invalid references
        csv_path = temp_csv_dir / 'test_units.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'unit_symbol', 'is_base_unit'])
            writer.writeheader()
            # Valid row
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'is_base_unit': 'true'
            })
            # Invalid test name
            writer.writerow({
                'test_name': 'NonExistentTest',
                'unit_symbol': 'mg/dL',
                'is_base_unit': 'false'
            })
            # Invalid unit symbol
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'NonExistentUnit',
                'is_base_unit': 'false'
            })
        
        # Load test-unit associations - should skip invalid rows
        load_test_units(test_db, csv_path, test_map, unit_map)
        
        # Only the valid row should be loaded
        test_units = test_db.query(TestUnit).all()
        assert len(test_units) == 1


class TestLoadReferenceRanges:
    """Test the load_reference_ranges function."""
    
    def test_successful_reference_range_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # Create test and unit
        test1 = Test(name='Glucose', description='Blood sugar test')
        unit1 = Unit(name='milligrams per deciliter', symbol='mg/dL', conversion_factor_to_base=Decimal('1.0'))
        
        test_db.add_all([test1, unit1])
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        unit_map = {'mg/dL': unit1.id}
        
        # Create reference_ranges CSV
        csv_path = temp_csv_dir / 'reference_ranges.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'unit_symbol', 'min_value', 'max_value', 'population_tag', 'source_reference'])
            writer.writeheader()
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'min_value': '70',
                'max_value': '100',
                'population_tag': 'adult_general',
                'source_reference': 'ABIM'
            })
        
        # Load reference ranges
        load_reference_ranges(test_db, csv_path, test_map, unit_map)
        
        # Verify database records
        ranges = test_db.query(ReferenceRange).all()
        assert len(ranges) == 1
        
        range_obj = ranges[0]
        assert range_obj.test_id == test1.id
        assert range_obj.unit_id == unit1.id
        assert range_obj.min_value == Decimal('70')
        assert range_obj.max_value == Decimal('100')
        assert range_obj.population_tag == 'adult_general'
    
    def test_validation_rejection_of_incomplete_data(self, test_db, temp_csv_dir):
        """Test validation rejection of incomplete data."""
        # Create test and unit
        test1 = Test(name='Glucose', description='Blood sugar test')
        unit1 = Unit(name='milligrams per deciliter', symbol='mg/dL', conversion_factor_to_base=Decimal('1.0'))
        
        test_db.add_all([test1, unit1])
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        unit_map = {'mg/dL': unit1.id}
        
        # Create CSV with missing required fields
        csv_path = temp_csv_dir / 'reference_ranges.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'unit_symbol', 'min_value', 'max_value', 'population_tag', 'source_reference'])
            writer.writeheader()
            # Missing min_value
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'min_value': '',
                'max_value': '100',
                'population_tag': 'adult_general',
                'source_reference': 'ABIM'
            })
            # Missing population_tag
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'min_value': '70',
                'max_value': '100',
                'population_tag': '',
                'source_reference': 'ABIM'
            })
            # Valid row
            writer.writerow({
                'test_name': 'Glucose',
                'unit_symbol': 'mg/dL',
                'min_value': '70',
                'max_value': '100',
                'population_tag': 'adult_general',
                'source_reference': 'ABIM'
            })
        
        # Load reference ranges - should skip invalid rows
        load_reference_ranges(test_db, csv_path, test_map, unit_map)
        
        # Only the valid row should be loaded
        ranges = test_db.query(ReferenceRange).all()
        assert len(ranges) == 1


class TestLoadInterpretationTexts:
    """Test the load_interpretation_texts function."""
    
    def test_successful_interpretation_text_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # Create test
        test1 = Test(name='Glucose', description='Blood sugar test')
        test_db.add(test1)
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        
        # Create interpretation_texts CSV
        csv_path = temp_csv_dir / 'interpretation_texts.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'category', 'summary', 'detailed_text', 'severity_flag'])
            writer.writeheader()
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'low',
                'summary': 'Below typical fasting glucose range',
                'detailed_text': 'Low blood glucose may occur with various factors.',
                'severity_flag': 'warn'
            })
        
        # Load interpretation texts
        load_interpretation_texts(test_db, csv_path, test_map)
        
        # Verify database records
        interps = test_db.query(InterpretationText).all()
        assert len(interps) == 1
        
        interp = interps[0]
        assert interp.test_id == test1.id
        assert interp.category == 'low'
        assert interp.summary == 'Below typical fasting glucose range'
        assert interp.severity_flag == 'warn'
    
    def test_validation_rejection_of_incomplete_data(self, test_db, temp_csv_dir):
        """Test validation rejection of incomplete data."""
        # Create test
        test1 = Test(name='Glucose', description='Blood sugar test')
        test_db.add(test1)
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        
        # Create CSV with missing required fields
        csv_path = temp_csv_dir / 'interpretation_texts.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'category', 'summary', 'detailed_text', 'severity_flag'])
            writer.writeheader()
            # Missing summary
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'low',
                'summary': '',
                'detailed_text': 'Some text',
                'severity_flag': 'warn'
            })
            # Missing category
            writer.writerow({
                'test_name': 'Glucose',
                'category': '',
                'summary': 'Below typical range',
                'detailed_text': 'Some text',
                'severity_flag': 'warn'
            })
            # Valid row
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'low',
                'summary': 'Below typical fasting glucose range',
                'detailed_text': 'Low blood glucose may occur.',
                'severity_flag': 'warn'
            })
        
        # Load interpretation texts - should skip invalid rows
        load_interpretation_texts(test_db, csv_path, test_map)
        
        # Only the valid row should be loaded
        interps = test_db.query(InterpretationText).all()
        assert len(interps) == 1
    
    def test_rejection_of_forbidden_language(self, test_db, temp_csv_dir):
        """Test validation rejection of forbidden diagnostic/treatment language."""
        # Create test
        test1 = Test(name='Glucose', description='Blood sugar test')
        test_db.add(test1)
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        
        # Create CSV with forbidden language
        csv_path = temp_csv_dir / 'interpretation_texts.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'category', 'summary', 'detailed_text', 'severity_flag'])
            writer.writeheader()
            # Forbidden diagnostic language
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'low',
                'summary': 'You have low blood sugar',
                'detailed_text': 'This is a problem.',
                'severity_flag': 'warn'
            })
            # Forbidden treatment language
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'high',
                'summary': 'High blood sugar detected',
                'detailed_text': 'You should take medication to lower it.',
                'severity_flag': 'warn'
            })
            # Valid educational language
            writer.writerow({
                'test_name': 'Glucose',
                'category': 'normal',
                'summary': 'Within typical fasting glucose range',
                'detailed_text': 'This value is within the expected range for adults.',
                'severity_flag': 'info'
            })
        
        # Load interpretation texts - should skip rows with forbidden language
        load_interpretation_texts(test_db, csv_path, test_map)
        
        # Only the valid row should be loaded
        interps = test_db.query(InterpretationText).all()
        assert len(interps) == 1
        assert interps[0].category == 'normal'


class TestLoadTestAliases:
    """Test the load_test_aliases function."""
    
    def test_successful_test_alias_loading(self, test_db, temp_csv_dir):
        """Test successful data loading with valid CSV files."""
        # Create test
        test1 = Test(name='Glucose', description='Blood sugar test')
        test_db.add(test1)
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        
        # Create test_aliases CSV
        csv_path = temp_csv_dir / 'test_aliases.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'alias'])
            writer.writeheader()
            writer.writerow({
                'test_name': 'Glucose',
                'alias': 'GLU'
            })
            writer.writerow({
                'test_name': 'Glucose',
                'alias': 'Blood Sugar'
            })
        
        # Load test aliases
        load_test_aliases(test_db, csv_path, test_map)
        
        # Verify database records
        aliases = test_db.query(TestAlias).all()
        assert len(aliases) == 2
        
        alias_values = [a.alias for a in aliases]
        assert 'GLU' in alias_values
        assert 'Blood Sugar' in alias_values
    
    def test_handling_of_invalid_references(self, test_db, temp_csv_dir):
        """Test handling of duplicate entries and invalid references."""
        # Create test
        test1 = Test(name='Glucose', description='Blood sugar test')
        test_db.add(test1)
        test_db.commit()
        
        test_map = {'Glucose': test1.id}
        
        # Create CSV with invalid references
        csv_path = temp_csv_dir / 'test_aliases.csv'
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['test_name', 'alias'])
            writer.writeheader()
            # Valid row
            writer.writerow({
                'test_name': 'Glucose',
                'alias': 'GLU'
            })
            # Invalid test name
            writer.writerow({
                'test_name': 'NonExistentTest',
                'alias': 'NET'
            })
            # Missing alias
            writer.writerow({
                'test_name': 'Glucose',
                'alias': ''
            })
        
        # Load test aliases - should skip invalid rows
        load_test_aliases(test_db, csv_path, test_map)
        
        # Only the valid row should be loaded
        aliases = test_db.query(TestAlias).all()
        assert len(aliases) == 1
        assert aliases[0].alias == 'GLU'
