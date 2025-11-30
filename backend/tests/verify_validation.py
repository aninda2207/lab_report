"""Simple verification script for validation utilities (no pytest required)."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.validation import (
    validate_test_data,
    validate_unit_data,
    validate_reference_range_data,
    validate_interpretation_text_data,
    validate_educational_language,
    ValidationError
)


def test_validate_test_data():
    """Test validate_test_data function."""
    print("Testing validate_test_data...")
    
    # Valid data should pass
    try:
        validate_test_data({
            'name': 'Glucose',
            'description': 'Measures blood sugar level'
        })
        print("  ✓ Valid test data passes")
    except ValidationError as e:
        print(f"  ✗ FAILED: {e}")
        return False
    
    # Missing name should fail
    try:
        validate_test_data({'description': 'Test'})
        print("  ✗ FAILED: Missing name should raise error")
        return False
    except ValidationError:
        print("  ✓ Missing name raises ValidationError")
    
    # Missing description should fail
    try:
        validate_test_data({'name': 'Test'})
        print("  ✗ FAILED: Missing description should raise error")
        return False
    except ValidationError:
        print("  ✓ Missing description raises ValidationError")
    
    return True


def test_validate_unit_data():
    """Test validate_unit_data function."""
    print("\nTesting validate_unit_data...")
    
    # Valid data should pass
    try:
        validate_unit_data({
            'name': 'milligrams per deciliter',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': '1.0'
        })
        print("  ✓ Valid unit data passes")
    except ValidationError as e:
        print(f"  ✗ FAILED: {e}")
        return False
    
    # Missing symbol should fail
    try:
        validate_unit_data({
            'name': 'test',
            'conversion_factor_to_base': '1.0'
        })
        print("  ✗ FAILED: Missing symbol should raise error")
        return False
    except ValidationError:
        print("  ✓ Missing symbol raises ValidationError")
    
    # Invalid conversion factor should fail
    try:
        validate_unit_data({
            'name': 'test',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': 'invalid'
        })
        print("  ✗ FAILED: Invalid conversion factor should raise error")
        return False
    except ValidationError:
        print("  ✓ Invalid conversion factor raises ValidationError")
    
    # Negative conversion factor should fail
    try:
        validate_unit_data({
            'name': 'test',
            'symbol': 'mg/dL',
            'conversion_factor_to_base': '-1.0'
        })
        print("  ✗ FAILED: Negative conversion factor should raise error")
        return False
    except ValidationError:
        print("  ✓ Negative conversion factor raises ValidationError")
    
    return True


def test_validate_reference_range_data():
    """Test validate_reference_range_data function."""
    print("\nTesting validate_reference_range_data...")
    
    # Valid data should pass
    try:
        validate_reference_range_data({
            'test_id': 1,
            'unit_id': 2,
            'min_value': '70',
            'max_value': '100',
            'population_tag': 'Adult general'
        })
        print("  ✓ Valid reference range data passes")
    except ValidationError as e:
        print(f"  ✗ FAILED: {e}")
        return False
    
    # Missing test_id should fail
    try:
        validate_reference_range_data({
            'unit_id': 2,
            'min_value': '70',
            'max_value': '100',
            'population_tag': 'Adult general'
        })
        print("  ✗ FAILED: Missing test_id should raise error")
        return False
    except ValidationError:
        print("  ✓ Missing test_id raises ValidationError")
    
    # Min > max should fail
    try:
        validate_reference_range_data({
            'test_id': 1,
            'unit_id': 2,
            'min_value': '100',
            'max_value': '70',
            'population_tag': 'Adult general'
        })
        print("  ✗ FAILED: Min > max should raise error")
        return False
    except ValidationError:
        print("  ✓ Min > max raises ValidationError")
    
    return True


def test_validate_interpretation_text_data():
    """Test validate_interpretation_text_data function."""
    print("\nTesting validate_interpretation_text_data...")
    
    # Valid data should pass
    try:
        validate_interpretation_text_data({
            'test_id': 1,
            'category': 'low',
            'summary': 'This value is below the typical range'
        })
        print("  ✓ Valid interpretation text data passes")
    except ValidationError as e:
        print(f"  ✗ FAILED: {e}")
        return False
    
    # Missing summary should fail
    try:
        validate_interpretation_text_data({
            'test_id': 1,
            'category': 'low'
        })
        print("  ✗ FAILED: Missing summary should raise error")
        return False
    except ValidationError:
        print("  ✓ Missing summary raises ValidationError")
    
    # Invalid category should fail
    try:
        validate_interpretation_text_data({
            'test_id': 1,
            'category': 'invalid',
            'summary': 'Test'
        })
        print("  ✗ FAILED: Invalid category should raise error")
        return False
    except ValidationError:
        print("  ✓ Invalid category raises ValidationError")
    
    return True


def test_validate_educational_language():
    """Test validate_educational_language function."""
    print("\nTesting validate_educational_language...")
    
    # Valid educational language should pass
    try:
        validate_educational_language(
            "This value is below the typical reference range for adults."
        )
        print("  ✓ Valid educational language passes")
    except ValidationError as e:
        print(f"  ✗ FAILED: {e}")
        return False
    
    # Forbidden diagnostic language should fail
    try:
        validate_educational_language("This result suggests you have diabetes.")
        print("  ✗ FAILED: Diagnostic language should raise error")
        return False
    except ValidationError:
        print("  ✓ Diagnostic language 'you have' raises ValidationError")
    
    # Forbidden treatment language should fail
    try:
        validate_educational_language("You should take medication to lower your levels.")
        print("  ✗ FAILED: Treatment language should raise error")
        return False
    except ValidationError:
        print("  ✓ Treatment language 'take medication' raises ValidationError")
    
    return True


def main():
    """Run all validation tests."""
    print("=" * 60)
    print("Validation Utilities Verification")
    print("=" * 60)
    
    all_passed = True
    
    all_passed &= test_validate_test_data()
    all_passed &= test_validate_unit_data()
    all_passed &= test_validate_reference_range_data()
    all_passed &= test_validate_interpretation_text_data()
    all_passed &= test_validate_educational_language()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All validation tests passed!")
        print("=" * 60)
        return 0
    else:
        print("✗ Some validation tests failed")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
