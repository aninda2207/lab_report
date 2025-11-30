"""Property-based tests for data validation.

Feature: lab-test-interpreter, Property 17: Data validation on load
Validates: Requirements 10.4

This module uses property-based testing to verify that data validation
correctly rejects invalid data records when required fields are missing.
"""
import pytest
from hypothesis import given, strategies as st, assume
from decimal import Decimal, InvalidOperation
from app.validation import (
    validate_test_data,
    validate_unit_data,
    validate_reference_range_data,
    validate_interpretation_text_data,
    ValidationError
)


def _is_valid_decimal(s):
    """Helper to check if a string can be parsed as a valid Decimal."""
    try:
        d = Decimal(str(s))
        return True
    except (InvalidOperation, ValueError, TypeError):
        return False


# Strategies for generating test data

@st.composite
def valid_test_data(draw):
    """Generate valid test data."""
    return {
        'name': draw(st.text(min_size=1, max_size=255).filter(lambda x: x.strip())),
        'description': draw(st.text(min_size=1, max_size=1000).filter(lambda x: x.strip())),
        'short_name': draw(st.one_of(st.none(), st.text(max_size=50))),
        'body_system': draw(st.one_of(st.none(), st.text(max_size=100))),
        'notes_general': draw(st.one_of(st.none(), st.text(max_size=1000))),
        'is_popular': draw(st.booleans())
    }


@st.composite
def valid_unit_data(draw):
    """Generate valid unit data."""
    return {
        'name': draw(st.text(min_size=1, max_size=100).filter(lambda x: x.strip())),
        'symbol': draw(st.text(min_size=1, max_size=20).filter(lambda x: x.strip())),
        'conversion_factor_to_base': draw(st.floats(min_value=0.0001, max_value=10000.0, allow_nan=False, allow_infinity=False))
    }


@st.composite
def valid_reference_range_data(draw):
    """Generate valid reference range data."""
    min_val = draw(st.floats(min_value=0.0, max_value=1000.0, allow_nan=False, allow_infinity=False))
    max_val = draw(st.floats(min_value=min_val, max_value=2000.0, allow_nan=False, allow_infinity=False))
    
    return {
        'test_id': draw(st.integers(min_value=1, max_value=10000)),
        'unit_id': draw(st.integers(min_value=1, max_value=10000)),
        'min_value': min_val,
        'max_value': max_val,
        'population_tag': draw(st.text(min_size=1, max_size=100).filter(lambda x: x.strip()))
    }


@st.composite
def valid_interpretation_text_data(draw):
    """Generate valid interpretation text data."""
    return {
        'test_id': draw(st.integers(min_value=1, max_value=10000)),
        'category': draw(st.sampled_from(['low', 'normal', 'high'])),
        'summary': draw(st.text(min_size=1, max_size=1000).filter(lambda x: x.strip())),
        'detailed_text': draw(st.one_of(st.none(), st.text(max_size=5000))),
        'severity_flag': draw(st.one_of(st.none(), st.sampled_from(['info', 'warn', 'critical_seek_help'])))
    }


# Property 17: Data validation on load
# For any data record being loaded, if required fields are missing, validation should reject it

class TestTestDataValidationProperty:
    """Property-based tests for test data validation."""
    
    @given(valid_test_data())
    def test_valid_test_data_passes(self, data):
        """Property: Valid test data with all required fields should pass validation."""
        # Should not raise
        validate_test_data(data)
    
    @given(valid_test_data())
    def test_missing_name_rejected(self, data):
        """Property: Test data without name should be rejected."""
        # Remove or empty the name field
        data['name'] = ''
        
        with pytest.raises(ValidationError, match="'name' is required"):
            validate_test_data(data)
    
    @given(valid_test_data())
    def test_missing_description_rejected(self, data):
        """Property: Test data without description should be rejected."""
        # Remove the description field
        del data['description']
        
        with pytest.raises(ValidationError, match="'description' is required"):
            validate_test_data(data)
    
    @given(st.text(min_size=256))
    def test_name_too_long_rejected(self, long_name):
        """Property: Test data with name exceeding 255 characters should be rejected."""
        data = {
            'name': long_name,
            'description': 'Valid description'
        }
        
        with pytest.raises(ValidationError, match="exceeds maximum length"):
            validate_test_data(data)


class TestUnitDataValidationProperty:
    """Property-based tests for unit data validation."""
    
    @given(valid_unit_data())
    def test_valid_unit_data_passes(self, data):
        """Property: Valid unit data with all required fields should pass validation."""
        # Should not raise
        validate_unit_data(data)
    
    @given(valid_unit_data())
    def test_missing_symbol_rejected(self, data):
        """Property: Unit data without symbol should be rejected."""
        # Remove the symbol field
        del data['symbol']
        
        with pytest.raises(ValidationError, match="'symbol' is required"):
            validate_unit_data(data)
    
    @given(valid_unit_data())
    def test_missing_conversion_factor_rejected(self, data):
        """Property: Unit data without conversion_factor_to_base should be rejected."""
        # Remove the conversion factor field
        del data['conversion_factor_to_base']
        
        with pytest.raises(ValidationError, match="'conversion_factor_to_base' is required"):
            validate_unit_data(data)
    
    @given(valid_unit_data(), st.floats(max_value=0.0, allow_nan=False, allow_infinity=False))
    def test_non_positive_conversion_factor_rejected(self, data, bad_factor):
        """Property: Unit data with non-positive conversion factor should be rejected."""
        data['conversion_factor_to_base'] = bad_factor
        
        with pytest.raises(ValidationError, match="must be positive"):
            validate_unit_data(data)
    
    @given(valid_unit_data(), st.text(min_size=1).filter(lambda x: x.strip() and not _is_valid_decimal(x)))
    def test_invalid_conversion_factor_rejected(self, data, bad_factor):
        """Property: Unit data with non-numeric conversion factor should be rejected."""
        data['conversion_factor_to_base'] = bad_factor
        
        with pytest.raises(ValidationError):
            validate_unit_data(data)


class TestReferenceRangeDataValidationProperty:
    """Property-based tests for reference range data validation."""
    
    @given(valid_reference_range_data())
    def test_valid_reference_range_data_passes(self, data):
        """Property: Valid reference range data with all required fields should pass validation."""
        # Should not raise
        validate_reference_range_data(data)
    
    @given(valid_reference_range_data())
    def test_missing_test_id_rejected(self, data):
        """Property: Reference range data without test_id should be rejected."""
        # Remove the test_id field
        del data['test_id']
        
        with pytest.raises(ValidationError, match="'test_id' is required"):
            validate_reference_range_data(data)
    
    @given(valid_reference_range_data())
    def test_missing_min_value_rejected(self, data):
        """Property: Reference range data without min_value should be rejected."""
        # Remove the min_value field
        del data['min_value']
        
        with pytest.raises(ValidationError, match="'min_value' is required"):
            validate_reference_range_data(data)
    
    @given(valid_reference_range_data())
    def test_missing_max_value_rejected(self, data):
        """Property: Reference range data without max_value should be rejected."""
        # Remove the max_value field
        del data['max_value']
        
        with pytest.raises(ValidationError, match="'max_value' is required"):
            validate_reference_range_data(data)
    
    @given(valid_reference_range_data())
    def test_missing_population_tag_rejected(self, data):
        """Property: Reference range data without population_tag should be rejected."""
        # Remove the population_tag field
        del data['population_tag']
        
        with pytest.raises(ValidationError, match="'population_tag' is required"):
            validate_reference_range_data(data)
    
    @given(st.floats(min_value=100.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
           st.floats(min_value=0.0, max_value=99.0, allow_nan=False, allow_infinity=False))
    def test_min_greater_than_max_rejected(self, min_val, max_val):
        """Property: Reference range data with min > max should be rejected."""
        assume(min_val > max_val)
        
        data = {
            'test_id': 1,
            'unit_id': 1,
            'min_value': min_val,
            'max_value': max_val,
            'population_tag': 'Adult general'
        }
        
        with pytest.raises(ValidationError, match="must be less than or equal to"):
            validate_reference_range_data(data)


class TestInterpretationTextDataValidationProperty:
    """Property-based tests for interpretation text data validation."""
    
    @given(valid_interpretation_text_data())
    def test_valid_interpretation_text_data_passes(self, data):
        """Property: Valid interpretation text data with all required fields should pass validation."""
        # Should not raise
        validate_interpretation_text_data(data)
    
    @given(valid_interpretation_text_data())
    def test_missing_test_id_rejected(self, data):
        """Property: Interpretation text data without test_id should be rejected."""
        # Remove the test_id field
        del data['test_id']
        
        with pytest.raises(ValidationError, match="'test_id' is required"):
            validate_interpretation_text_data(data)
    
    @given(valid_interpretation_text_data())
    def test_missing_category_rejected(self, data):
        """Property: Interpretation text data without category should be rejected."""
        # Remove the category field
        del data['category']
        
        with pytest.raises(ValidationError, match="'category' is required"):
            validate_interpretation_text_data(data)
    
    @given(valid_interpretation_text_data())
    def test_missing_summary_rejected(self, data):
        """Property: Interpretation text data without summary should be rejected."""
        # Remove the summary field
        del data['summary']
        
        with pytest.raises(ValidationError, match="'summary' is required"):
            validate_interpretation_text_data(data)
    
    @given(valid_interpretation_text_data(), st.text(min_size=1).filter(lambda x: x.strip() and x.lower() not in ['low', 'normal', 'high']))
    def test_invalid_category_rejected(self, data, invalid_category):
        """Property: Interpretation text data with invalid category should be rejected."""
        data['category'] = invalid_category
        
        with pytest.raises(ValidationError, match="must be one of: low, normal, high"):
            validate_interpretation_text_data(data)
    
    @given(valid_interpretation_text_data(), st.text(min_size=1).filter(lambda x: x not in ['info', 'warn', 'critical_seek_help']))
    def test_invalid_severity_flag_rejected(self, data, invalid_flag):
        """Property: Interpretation text data with invalid severity_flag should be rejected."""
        data['severity_flag'] = invalid_flag
        
        with pytest.raises(ValidationError, match="must be one of: info, warn, critical_seek_help"):
            validate_interpretation_text_data(data)
