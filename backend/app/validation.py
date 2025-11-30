"""Data validation utilities for the Lab Test Interpreter.

This module provides validation functions for all data types loaded into the system,
ensuring data integrity and compliance with requirements.
"""
from typing import Dict, List, Optional, Any
from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_test_data(data: Dict[str, Any], row_num: Optional[int] = None) -> None:
    """
    Validate test data according to requirements.
    
    Required fields: name, description
    
    Args:
        data: Dictionary containing test data
        row_num: Optional row number for error reporting
        
    Raises:
        ValidationError: If validation fails
    """
    location = f" (row {row_num})" if row_num else ""
    
    # Check required fields
    if not data.get('name') or not str(data['name']).strip():
        raise ValidationError(f"Test data{location}: 'name' is required and cannot be empty")
    
    if not data.get('description') or not str(data['description']).strip():
        raise ValidationError(f"Test data{location}: 'description' is required and cannot be empty")
    
    # Validate name length
    name = str(data['name']).strip()
    if len(name) > 255:
        raise ValidationError(f"Test data{location}: 'name' exceeds maximum length of 255 characters")
    
    # Validate short_name length if provided
    if data.get('short_name'):
        short_name = str(data['short_name']).strip()
        if short_name and len(short_name) > 50:
            raise ValidationError(f"Test data{location}: 'short_name' exceeds maximum length of 50 characters")
    
    # Validate body_system length if provided
    if data.get('body_system'):
        body_system = str(data['body_system']).strip()
        if body_system and len(body_system) > 100:
            raise ValidationError(f"Test data{location}: 'body_system' exceeds maximum length of 100 characters")


def validate_unit_data(data: Dict[str, Any], row_num: Optional[int] = None) -> None:
    """
    Validate unit data according to requirements.
    
    Required fields: name, symbol, conversion_factor
    
    Args:
        data: Dictionary containing unit data
        row_num: Optional row number for error reporting
        
    Raises:
        ValidationError: If validation fails
    """
    location = f" (row {row_num})" if row_num else ""
    
    # Check required fields
    if not data.get('name') or not str(data['name']).strip():
        raise ValidationError(f"Unit data{location}: 'name' is required and cannot be empty")
    
    if not data.get('symbol') or not str(data['symbol']).strip():
        raise ValidationError(f"Unit data{location}: 'symbol' is required and cannot be empty")
    
    if 'conversion_factor_to_base' not in data or data['conversion_factor_to_base'] is None:
        raise ValidationError(f"Unit data{location}: 'conversion_factor_to_base' is required")
    
    # Validate conversion factor is a valid positive number
    try:
        conversion_factor = Decimal(str(data['conversion_factor_to_base']))
        if conversion_factor <= 0:
            raise ValidationError(f"Unit data{location}: 'conversion_factor_to_base' must be positive")
    except (InvalidOperation, ValueError, TypeError):
        raise ValidationError(f"Unit data{location}: 'conversion_factor_to_base' must be a valid number")
    
    # Validate name length
    name = str(data['name']).strip()
    if len(name) > 100:
        raise ValidationError(f"Unit data{location}: 'name' exceeds maximum length of 100 characters")
    
    # Validate symbol length
    symbol = str(data['symbol']).strip()
    if len(symbol) > 20:
        raise ValidationError(f"Unit data{location}: 'symbol' exceeds maximum length of 20 characters")


def validate_reference_range_data(data: Dict[str, Any], row_num: Optional[int] = None) -> None:
    """
    Validate reference range data according to requirements.
    
    Required fields: test_id, unit_id, min_value, max_value, population_tag
    
    Args:
        data: Dictionary containing reference range data
        row_num: Optional row number for error reporting
        
    Raises:
        ValidationError: If validation fails
    """
    location = f" (row {row_num})" if row_num else ""
    
    # Check required fields
    if 'test_id' not in data or data['test_id'] is None:
        raise ValidationError(f"Reference range data{location}: 'test_id' is required")
    
    if 'unit_id' not in data or data['unit_id'] is None:
        raise ValidationError(f"Reference range data{location}: 'unit_id' is required")
    
    if 'min_value' not in data or data['min_value'] is None or str(data['min_value']).strip() == '':
        raise ValidationError(f"Reference range data{location}: 'min_value' is required")
    
    if 'max_value' not in data or data['max_value'] is None or str(data['max_value']).strip() == '':
        raise ValidationError(f"Reference range data{location}: 'max_value' is required")
    
    if not data.get('population_tag') or not str(data['population_tag']).strip():
        raise ValidationError(f"Reference range data{location}: 'population_tag' is required and cannot be empty")
    
    # Validate test_id is a positive integer
    try:
        test_id = int(data['test_id'])
        if test_id <= 0:
            raise ValidationError(f"Reference range data{location}: 'test_id' must be a positive integer")
    except (ValueError, TypeError):
        raise ValidationError(f"Reference range data{location}: 'test_id' must be a valid integer")
    
    # Validate unit_id is a positive integer
    try:
        unit_id = int(data['unit_id'])
        if unit_id <= 0:
            raise ValidationError(f"Reference range data{location}: 'unit_id' must be a positive integer")
    except (ValueError, TypeError):
        raise ValidationError(f"Reference range data{location}: 'unit_id' must be a valid integer")
    
    # Validate min_value and max_value are valid numbers
    try:
        min_value = Decimal(str(data['min_value']))
    except (InvalidOperation, ValueError, TypeError):
        raise ValidationError(f"Reference range data{location}: 'min_value' must be a valid number")
    
    try:
        max_value = Decimal(str(data['max_value']))
    except (InvalidOperation, ValueError, TypeError):
        raise ValidationError(f"Reference range data{location}: 'max_value' must be a valid number")
    
    # Validate min_value <= max_value
    if min_value > max_value:
        raise ValidationError(f"Reference range data{location}: 'min_value' must be less than or equal to 'max_value'")
    
    # Validate population_tag length
    population_tag = str(data['population_tag']).strip()
    if len(population_tag) > 100:
        raise ValidationError(f"Reference range data{location}: 'population_tag' exceeds maximum length of 100 characters")


def validate_interpretation_text_data(data: Dict[str, Any], row_num: Optional[int] = None) -> None:
    """
    Validate interpretation text data according to requirements.
    
    Required fields: test_id, category, summary
    
    Args:
        data: Dictionary containing interpretation text data
        row_num: Optional row number for error reporting
        
    Raises:
        ValidationError: If validation fails
    """
    location = f" (row {row_num})" if row_num else ""
    
    # Check required fields
    if 'test_id' not in data or data['test_id'] is None:
        raise ValidationError(f"Interpretation text data{location}: 'test_id' is required")
    
    if not data.get('category') or not str(data['category']).strip():
        raise ValidationError(f"Interpretation text data{location}: 'category' is required and cannot be empty")
    
    if not data.get('summary') or not str(data['summary']).strip():
        raise ValidationError(f"Interpretation text data{location}: 'summary' is required and cannot be empty")
    
    # Validate test_id is a positive integer
    try:
        test_id = int(data['test_id'])
        if test_id <= 0:
            raise ValidationError(f"Interpretation text data{location}: 'test_id' must be a positive integer")
    except (ValueError, TypeError):
        raise ValidationError(f"Interpretation text data{location}: 'test_id' must be a valid integer")
    
    # Validate category is one of the allowed values
    category = str(data['category']).strip().lower()
    if category not in ['low', 'normal', 'high']:
        raise ValidationError(
            f"Interpretation text data{location}: 'category' must be one of: low, normal, high (got '{category}')"
        )
    
    # Validate severity_flag if provided
    if data.get('severity_flag'):
        severity_flag = str(data['severity_flag']).strip()
        if severity_flag and severity_flag not in ['info', 'warn', 'critical_seek_help']:
            raise ValidationError(
                f"Interpretation text data{location}: 'severity_flag' must be one of: info, warn, critical_seek_help"
            )
    
    # Validate category length
    if len(category) > 20:
        raise ValidationError(f"Interpretation text data{location}: 'category' exceeds maximum length of 20 characters")


def validate_educational_language(text: str, context: str = "") -> None:
    """
    Validate that text does not contain forbidden diagnostic or treatment language.
    
    This ensures compliance with Requirements 5.2, 5.3, 5.4 - the system must use
    educational language and avoid suggesting diagnosis or treatment.
    
    Args:
        text: The text to validate
        context: Optional context for error reporting (e.g., "test_name (category)")
        
    Raises:
        ValidationError: If forbidden language is detected
    """
    if not text:
        return
    
    text_lower = text.lower()
    location = f" in {context}" if context else ""
    
    # Forbidden diagnostic phrases
    diagnostic_phrases = [
        "you have", "you are diagnosed", "diagnosed with", "you suffer from",
        "your diagnosis", "this means you have", "you've been diagnosed"
    ]
    
    # Forbidden treatment phrases
    treatment_phrases = [
        "take medication", "prescribe", "you should take", "start taking",
        "medication dosage", "drug therapy", "begin treatment with",
        "take this drug", "recommended dose"
    ]
    
    # Check for diagnostic language
    for phrase in diagnostic_phrases:
        if phrase in text_lower:
            raise ValidationError(
                f"Forbidden diagnostic language detected{location}: '{phrase}'. "
                "Use educational language instead (e.g., 'This value is below the typical range')."
            )
    
    # Check for treatment suggestions
    for phrase in treatment_phrases:
        if phrase in text_lower:
            raise ValidationError(
                f"Forbidden treatment language detected{location}: '{phrase}'. "
                "The system must not suggest specific treatments or medications."
            )


def validate_all_required_fields(
    data: Dict[str, Any], 
    required_fields: List[str], 
    data_type: str,
    row_num: Optional[int] = None
) -> None:
    """
    Generic validation function to check that all required fields are present and non-empty.
    
    Args:
        data: Dictionary containing the data to validate
        required_fields: List of field names that are required
        data_type: Type of data being validated (for error messages)
        row_num: Optional row number for error reporting
        
    Raises:
        ValidationError: If any required field is missing or empty
    """
    location = f" (row {row_num})" if row_num else ""
    missing_fields = []
    
    for field in required_fields:
        if field not in data or data[field] is None:
            missing_fields.append(field)
        elif isinstance(data[field], str) and not data[field].strip():
            missing_fields.append(field)
    
    if missing_fields:
        raise ValidationError(
            f"{data_type}{location}: Missing or empty required fields: {', '.join(missing_fields)}"
        )
