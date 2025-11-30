"""Verification script for language safety validation.

This script demonstrates that the language safety checker correctly:
1. Identifies forbidden diagnostic language
2. Identifies forbidden treatment language
3. Accepts valid educational language
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.validation import validate_educational_language, ValidationError


def test_forbidden_diagnostic_examples():
    """Test that forbidden diagnostic phrases are caught."""
    print("\n=== Testing Forbidden Diagnostic Language ===")
    
    forbidden_examples = [
        "You have diabetes based on this result.",
        "This means you are diagnosed with anemia.",
        "You suffer from hyperthyroidism.",
        "Your diagnosis is kidney disease.",
    ]
    
    for text in forbidden_examples:
        try:
            validate_educational_language(text, "test example")
            print(f"  ✗ FAILED: Should have rejected: '{text[:50]}...'")
        except ValidationError as e:
            print(f"  ✓ PASSED: Correctly rejected diagnostic language")
            print(f"    Text: '{text[:50]}...'")
            print(f"    Error: {str(e)[:80]}...")


def test_forbidden_treatment_examples():
    """Test that forbidden treatment phrases are caught."""
    print("\n=== Testing Forbidden Treatment Language ===")
    
    forbidden_examples = [
        "You should take medication to lower your glucose.",
        "Your doctor will prescribe insulin for this condition.",
        "Start taking metformin 500mg twice daily.",
        "The recommended dose is 10mg per day.",
    ]
    
    for text in forbidden_examples:
        try:
            validate_educational_language(text, "test example")
            print(f"  ✗ FAILED: Should have rejected: '{text[:50]}...'")
        except ValidationError as e:
            print(f"  ✓ PASSED: Correctly rejected treatment language")
            print(f"    Text: '{text[:50]}...'")
            print(f"    Error: {str(e)[:80]}...")


def test_valid_educational_examples():
    """Test that valid educational language is accepted."""
    print("\n=== Testing Valid Educational Language ===")
    
    valid_examples = [
        "This value is below the typical reference range for adults.",
        "Elevated glucose may indicate prediabetes or diabetes.",
        "Low hemoglobin may result from iron deficiency or other causes.",
        "Consult a healthcare provider for proper evaluation and guidance.",
        "Lifestyle modifications including diet and exercise may help.",
    ]
    
    for text in valid_examples:
        try:
            validate_educational_language(text, "test example")
            print(f"  ✓ PASSED: Correctly accepted educational language")
            print(f"    Text: '{text[:60]}...'")
        except ValidationError as e:
            print(f"  ✗ FAILED: Should have accepted: '{text[:50]}...'")
            print(f"    Error: {str(e)}")


def test_actual_csv_data():
    """Test a sample from the actual CSV data."""
    print("\n=== Testing Actual CSV Data Samples ===")
    
    csv_samples = [
        "Below typical fasting glucose range",
        "Low blood glucose (hypoglycemia) may occur with excessive insulin, certain medications, prolonged fasting, or excessive alcohol consumption.",
        "Consult a healthcare provider for proper evaluation and guidance.",
        "Lifestyle modifications including diet and exercise may help improve glucose control.",
    ]
    
    for text in csv_samples:
        try:
            validate_educational_language(text, "CSV sample")
            print(f"  ✓ PASSED: CSV text is valid")
            print(f"    Text: '{text[:60]}...'")
        except ValidationError as e:
            print(f"  ✗ FAILED: CSV text was rejected")
            print(f"    Text: '{text[:50]}...'")
            print(f"    Error: {str(e)}")


def main():
    """Run all verification tests."""
    print("=" * 70)
    print("Language Safety Validation Verification")
    print("=" * 70)
    
    test_forbidden_diagnostic_examples()
    test_forbidden_treatment_examples()
    test_valid_educational_examples()
    test_actual_csv_data()
    
    print("\n" + "=" * 70)
    print("Verification Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
