# Data Validation Utilities

This document describes the data validation utilities implemented for the Lab Test Interpreter application.

## Overview

The validation module (`app/validation.py`) provides comprehensive validation functions for all data types loaded into the system. These utilities ensure data integrity and compliance with Requirements 10.4 from the specification.

## Validation Functions

### 1. `validate_test_data(data, row_num=None)`

Validates test data according to requirements.

**Required fields:**
- `name` (string, max 255 chars) - Test name
- `description` (string) - Test description

**Optional fields:**
- `short_name` (string, max 50 chars)
- `body_system` (string, max 100 chars)
- `notes_general` (text)
- `is_popular` (boolean)

**Example:**
```python
from app.validation import validate_test_data, ValidationError

try:
    validate_test_data({
        'name': 'Glucose',
        'description': 'Measures blood sugar level'
    })
except ValidationError as e:
    print(f"Validation failed: {e}")
```

### 2. `validate_unit_data(data, row_num=None)`

Validates unit data according to requirements.

**Required fields:**
- `name` (string, max 100 chars) - Unit name
- `symbol` (string, max 20 chars) - Unit symbol
- `conversion_factor_to_base` (positive decimal) - Conversion factor

**Example:**
```python
validate_unit_data({
    'name': 'milligrams per deciliter',
    'symbol': 'mg/dL',
    'conversion_factor_to_base': '1.0'
})
```

### 3. `validate_reference_range_data(data, row_num=None)`

Validates reference range data according to requirements.

**Required fields:**
- `test_id` (positive integer) - Foreign key to test
- `unit_id` (positive integer) - Foreign key to unit
- `min_value` (decimal) - Minimum value of range
- `max_value` (decimal) - Maximum value of range (must be >= min_value)
- `population_tag` (string, max 100 chars) - Population identifier

**Optional fields:**
- `source_reference` (text) - Citation or reference

**Example:**
```python
validate_reference_range_data({
    'test_id': 1,
    'unit_id': 2,
    'min_value': '70',
    'max_value': '100',
    'population_tag': 'Adult general'
})
```

### 4. `validate_interpretation_text_data(data, row_num=None)`

Validates interpretation text data according to requirements.

**Required fields:**
- `test_id` (positive integer) - Foreign key to test
- `category` (string) - Must be one of: 'low', 'normal', 'high'
- `summary` (text) - Summary interpretation text

**Optional fields:**
- `detailed_text` (text) - Detailed interpretation
- `severity_flag` (string) - Must be one of: 'info', 'warn', 'critical_seek_help'

**Example:**
```python
validate_interpretation_text_data({
    'test_id': 1,
    'category': 'low',
    'summary': 'This value is below the typical range'
})
```

### 5. `validate_educational_language(text, context="")`

Validates that text does not contain forbidden diagnostic or treatment language.

This ensures compliance with Requirements 5.2, 5.3, 5.4 - the system must use educational language and avoid suggesting diagnosis or treatment.

**Forbidden diagnostic phrases:**
- "you have"
- "you are diagnosed"
- "diagnosed with"
- "you suffer from"
- "your diagnosis"
- "this means you have"

**Forbidden treatment phrases:**
- "take medication"
- "prescribe"
- "you should take"
- "start taking"
- "medication dosage"
- "drug therapy"
- "begin treatment with"

**Example:**
```python
# Valid educational language
validate_educational_language(
    "This value is below the typical reference range for adults."
)

# Invalid - raises ValidationError
validate_educational_language(
    "This result suggests you have diabetes."
)
```

### 6. `validate_all_required_fields(data, required_fields, data_type, row_num=None)`

Generic validation function to check that all required fields are present and non-empty.

**Example:**
```python
validate_all_required_fields(
    data={'name': 'Test', 'value': '123'},
    required_fields=['name', 'value', 'unit'],
    data_type='Test Data',
    row_num=5
)
# Raises: ValidationError: Test Data (row 5): Missing or empty required fields: unit
```

## ValidationError Exception

All validation functions raise `ValidationError` when validation fails. This custom exception provides clear error messages indicating:
- What validation failed
- Which field(s) caused the failure
- Row number (if provided)
- Suggested corrections

## Integration with Data Loading

The validation utilities are integrated into the data loading script (`scripts/load_initial_data.py`):

```python
from app.validation import (
    validate_test_data,
    validate_unit_data,
    validate_reference_range_data,
    validate_interpretation_text_data,
    validate_educational_language,
    ValidationError
)

# Example usage in data loading
try:
    validate_test_data(row, row_num)
    # Create and save test object
except ValidationError as e:
    print(f"  ✗ {e}")
    continue  # Skip invalid row
```

## Testing

Comprehensive tests are provided in `tests/test_validation.py` covering:
- Valid data passes validation
- Missing required fields raise errors
- Invalid data types raise errors
- Field length constraints are enforced
- Educational language compliance is enforced

Run tests with:
```bash
pytest tests/test_validation.py -v
```

## Requirements Mapping

This validation module implements **Requirement 10.4**:
> WHEN loading initial data THEN the Lab Test Interpreter SHALL validate that all required fields are present for tests, units, and ranges

The validation ensures:
- ✓ Test data has required fields: name, description
- ✓ Unit data has required fields: name, symbol, conversion_factor
- ✓ Reference range data has required fields: test_id, unit_id, min_value, max_value, population_tag
- ✓ Interpretation text data has required fields: test_id, category, summary
- ✓ Educational language compliance (Requirements 5.2, 5.3, 5.4)

## Best Practices

1. **Always validate before database insertion**: Call validation functions before creating SQLAlchemy model instances
2. **Provide row numbers**: Include row numbers in validation calls for better error reporting
3. **Handle ValidationError gracefully**: Catch and log validation errors, continue processing other records
4. **Validate educational content**: Always run `validate_educational_language()` on interpretation texts
5. **Use type hints**: The validation functions use type hints for better IDE support

## Future Enhancements

Potential improvements for future versions:
- Add validation for age and sex-specific ranges
- Implement custom validation rules via configuration
- Add support for batch validation with detailed reports
- Integrate with API request validation using Pydantic
