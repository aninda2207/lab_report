"""Tests for data validation utilities."""
import pytest
from decimal import Decimal
from app.validation import (
    validate_test_data,
    validate_unit_data,
    validate_reference_range_data,
    validate_interpretation_text_data,
    validate_educational_language,
    ValidationError
)


class TestValidateTestData:
    """Tests for validate_test_data function."""
    
    def test_valid_test_data(self):
        """Test that valid test data passes validation."""
        data = {
            'name': 'Glucose',
            'description': 'Measures blood sugar level',
            'short_name': 'GLU',
            'body_system': 'Endocrine'
        }
        # Should not raise
        validate_test_data(data)
    
    def test_missing_name(self):
        """Test that missing name raises ValidationError."""
        data = {
            'description': 'Measures blood sugar level'
        }
        with pytest.raises(ValidationError, match="'name' is required"):
            validate_test_data(data)
    
    def test_empty_name(self):
        """Test that empty name raises ValidationError."""
        data = {
            'name': '   ',
            'description': 'Measures blood sugar level'
        }
        with pytest.raises(ValidationError, match="'name' is required"):
            validate_test_data(data)
    
    def test_missing_description(self):
        """Test that missing description raises ValidationError."""
        data = {
            'name': 'Glucose'
        }
        with pytest.raises(ValidationError, match="'description' is required"):
            validate_test_data(data)
    
    def test_name_too_long(self):
        """Test that name exceeding max length raises ValidationError."""
        data = {
            'name': 'A' * 256,
            'description': 'Test description'
        }
        with pytest.raises(ValidationError, match="exceeds maximum length"):
            validate_test_data(data)


class TestValidateUnitData:
    """Tests for validate_unit_data function."""
    
    def test_valid_unit_data(self):
        """Test that valid unit data passes validation."""
        data = {
            'name': 'milligrams per deciliter',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': '1.0'
        }
        # Should not raise
        validate_unit_data(data)
    
    def test_missing_symbol(self):
        """Test that missing symbol raises ValidationError."""
        data = {
            'name': 'milligrams per deciliter',
            'conversion_factor_to_base': '1.0'
        }
        with pytest.raises(ValidationError, match="'symbol' is required"):
            validate_unit_data(data)
    
    def test_missing_conversion_factor(self):
        """Test that missing conversion factor raises ValidationError."""
        data = {
            'name': 'milligrams per deciliter',
            'symbol': 'mg/dL'
        }
        with pytest.raises(ValidationError, match="'conversion_factor_to_base' is required"):
            validate_unit_data(data)
    
    def test_invalid_conversion_factor(self):
        """Test that invalid conversion factor raises ValidationError."""
        data = {
            'name': 'milligrams per deciliter',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': 'not_a_number'
        }
        with pytest.raises(ValidationError, match="must be a valid number"):
            validate_unit_data(data)
    
    def test_negative_conversion_factor(self):
        """Test that negative conversion factor raises ValidationError."""
        data = {
            'name': 'milligrams per deciliter',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': '-1.0'
        }
        with pytest.raises(ValidationError, match="must be positive"):
            validate_unit_data(data)


class TestValidateReferenceRangeData:
    """Tests for validate_reference_range_data function."""
    
    def test_valid_reference_range_data(self):
        """Test that valid reference range data passes validation."""
        data = {
            'test_id': 1,
            'unit_id': 2,
            'min_value': '70',
            'max_value': '100',
            'population_tag': 'Adult general'
        }
        # Should not raise
        validate_reference_range_data(data)
    
    def test_missing_test_id(self):
        """Test that missing test_id raises ValidationError."""
        data = {
            'unit_id': 2,
            'min_value': '70',
            'max_value': '100',
            'population_tag': 'Adult general'
        }
        with pytest.raises(ValidationError, match="'test_id' is required"):
            validate_reference_range_data(data)
    
    def test_missing_min_value(self):
        """Test that missing min_value raises ValidationError."""
        data = {
            'test_id': 1,
            'unit_id': 2,
            'max_value': '100',
            'population_tag': 'Adult general'
        }
        with pytest.raises(ValidationError, match="'min_value' is required"):
            validate_reference_range_data(data)
    
    def test_invalid_min_value(self):
        """Test that invalid min_value raises ValidationError."""
        data = {
            'test_id': 1,
            'unit_id': 2,
            'min_value': 'invalid',
            'max_value': '100',
            'population_tag': 'Adult general'
        }
        with pytest.raises(ValidationError, match="'min_value' must be a valid number"):
            validate_reference_range_data(data)
    
    def test_min_greater_than_max(self):
        """Test that min > max raises ValidationError."""
        data = {
            'test_id': 1,
            'unit_id': 2,
            'min_value': '100',
            'max_value': '70',
            'population_tag': 'Adult general'
        }
        with pytest.raises(ValidationError, match="must be less than or equal to"):
            validate_reference_range_data(data)


class TestValidateInterpretationTextData:
    """Tests for validate_interpretation_text_data function."""
    
    def test_valid_interpretation_text_data(self):
        """Test that valid interpretation text data passes validation."""
        data = {
            'test_id': 1,
            'category': 'low',
            'summary': 'This value is below the typical range'
        }
        # Should not raise
        validate_interpretation_text_data(data)
    
    def test_missing_category(self):
        """Test that missing category raises ValidationError."""
        data = {
            'test_id': 1,
            'summary': 'This value is below the typical range'
        }
        with pytest.raises(ValidationError, match="'category' is required"):
            validate_interpretation_text_data(data)
    
    def test_missing_summary(self):
        """Test that missing summary raises ValidationError."""
        data = {
            'test_id': 1,
            'category': 'low'
        }
        with pytest.raises(ValidationError, match="'summary' is required"):
            validate_interpretation_text_data(data)
    
    def test_invalid_category(self):
        """Test that invalid category raises ValidationError."""
        data = {
            'test_id': 1,
            'category': 'invalid',
            'summary': 'This value is below the typical range'
        }
        with pytest.raises(ValidationError, match="must be one of: low, normal, high"):
            validate_interpretation_text_data(data)
    
    def test_invalid_severity_flag(self):
        """Test that invalid severity flag raises ValidationError."""
        data = {
            'test_id': 1,
            'category': 'low',
            'summary': 'This value is below the typical range',
            'severity_flag': 'invalid'
        }
        with pytest.raises(ValidationError, match="must be one of: info, warn, critical_seek_help"):
            validate_interpretation_text_data(data)


class TestValidateEducationalLanguage:
    """Tests for validate_educational_language function.
    
    Requirements 5.2, 5.3, 5.4: The system must use educational language
    and avoid suggesting diagnosis or treatment.
    """
    
    # Tests for detection of diagnostic language
    
    def test_diagnostic_language_you_have(self):
        """Test detection of 'you have' diagnostic phrase."""
        text = "This result suggests you have diabetes."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_you_are_diagnosed(self):
        """Test detection of 'you are diagnosed' diagnostic phrase."""
        text = "Based on this, you are diagnosed with hypothyroidism."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_diagnosed_with(self):
        """Test detection of 'diagnosed with' diagnostic phrase."""
        text = "You may be diagnosed with anemia based on this value."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_you_suffer_from(self):
        """Test detection of 'you suffer from' diagnostic phrase."""
        text = "This indicates you suffer from kidney disease."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_your_diagnosis(self):
        """Test detection of 'your diagnosis' diagnostic phrase."""
        text = "Your diagnosis is likely diabetes mellitus."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_this_means_you_have(self):
        """Test detection of 'this means you have' diagnostic phrase."""
        text = "This means you have elevated cholesterol levels."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    def test_diagnostic_language_case_insensitive(self):
        """Test that diagnostic language detection is case-insensitive."""
        text = "This result suggests YOU HAVE diabetes."
        with pytest.raises(ValidationError, match="Forbidden diagnostic language"):
            validate_educational_language(text)
    
    # Tests for detection of treatment suggestions
    
    def test_treatment_language_take_medication(self):
        """Test detection of 'take medication' treatment phrase."""
        text = "You should take medication to lower your levels."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_prescribe(self):
        """Test detection of 'prescribe' treatment phrase."""
        text = "Your doctor may prescribe medication for this condition."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_you_should_take(self):
        """Test detection of 'you should take' treatment phrase."""
        text = "You should take iron supplements daily."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_start_taking(self):
        """Test detection of 'start taking' treatment phrase."""
        text = "Consider start taking vitamin D supplements."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_medication_dosage(self):
        """Test detection of 'medication dosage' treatment phrase."""
        text = "The medication dosage should be adjusted accordingly."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_drug_therapy(self):
        """Test detection of 'drug therapy' treatment phrase."""
        text = "Drug therapy may be necessary for this condition."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_begin_treatment_with(self):
        """Test detection of 'begin treatment with' treatment phrase."""
        text = "You may need to begin treatment with insulin."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    def test_treatment_language_case_insensitive(self):
        """Test that treatment language detection is case-insensitive."""
        text = "Your doctor may PRESCRIBE medication."
        with pytest.raises(ValidationError, match="Forbidden treatment language"):
            validate_educational_language(text)
    
    # Tests for approval of appropriate educational language
    
    def test_valid_educational_language_below_range(self):
        """Test that educational language about being below range is accepted."""
        text = "This value is below the typical reference range for adults."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_above_range(self):
        """Test that educational language about being above range is accepted."""
        text = "This value is above the typical reference range for adults."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_may_indicate(self):
        """Test that educational language using 'may indicate' is accepted."""
        text = "Elevated glucose may indicate prediabetes or diabetes."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_may_result_from(self):
        """Test that educational language using 'may result from' is accepted."""
        text = "Low hemoglobin may result from iron deficiency or other causes."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_consult_provider(self):
        """Test that educational language advising consultation is accepted."""
        text = "Consult a healthcare provider for proper evaluation and guidance."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_lifestyle_modifications(self):
        """Test that educational language about lifestyle is accepted."""
        text = "Lifestyle modifications including diet and exercise may help."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_factors_affecting(self):
        """Test that educational language about factors is accepted."""
        text = "Various factors can affect this test result including medications, diet, and hydration."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_typical_range(self):
        """Test that educational language about typical ranges is accepted."""
        text = "This falls within the typical range for healthy adults."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_further_testing(self):
        """Test that educational language about further testing is accepted."""
        text = "Further testing may be needed to determine the underlying cause."
        # Should not raise
        validate_educational_language(text)
    
    def test_valid_educational_language_multiple_sentences(self):
        """Test that valid educational language with multiple sentences is accepted."""
        text = ("This value is below the typical reference range. "
                "Low levels may result from various factors. "
                "Consult a healthcare provider for proper evaluation.")
        # Should not raise
        validate_educational_language(text)
    
    # Edge cases
    
    def test_empty_text(self):
        """Test that empty text passes validation."""
        # Should not raise
        validate_educational_language("")
        validate_educational_language(None)
    
    def test_context_parameter_in_error_message(self):
        """Test that context parameter appears in error message."""
        text = "You have diabetes."
        context = "Glucose (high)"
        with pytest.raises(ValidationError, match="in Glucose \\(high\\)"):
            validate_educational_language(text, context)
