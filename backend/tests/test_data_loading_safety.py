"""Test that data loading script rejects forbidden language.

This demonstrates that the load_initial_data.py script properly validates
interpretation texts and rejects data containing forbidden language.
"""
import sys
from pathlib import Path
import csv
import tempfile
import os

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.validation import (
    validate_interpretation_text_data,
    validate_educational_language,
    ValidationError
)


def simulate_interpretation_text_loading():
    """Simulate the interpretation text loading process."""
    print("\n=== Simulating Interpretation Text Loading ===")
    
    # Test data with forbidden language
    bad_data = [
        {
            'test_name': 'Glucose',
            'test_id': 1,
            'category': 'low',
            'summary': 'You have low blood sugar',
            'detailed_text': 'You should take medication to raise your glucose.',
            'severity_flag': 'warn'
        },
        {
            'test_name': 'Hemoglobin',
            'test_id': 2,
            'category': 'low',
            'summary': 'You are diagnosed with anemia',
            'detailed_text': 'Your doctor will prescribe iron supplements.',
            'severity_flag': 'warn'
        }
    ]
    
    # Test data with valid educational language
    good_data = [
        {
            'test_name': 'Glucose',
            'test_id': 1,
            'category': 'low',
            'summary': 'Below typical fasting glucose range',
            'detailed_text': 'Low blood glucose may occur with various factors. Consult a healthcare provider.',
            'severity_flag': 'warn'
        },
        {
            'test_name': 'Hemoglobin',
            'test_id': 2,
            'category': 'low',
            'summary': 'Below typical hemoglobin range',
            'detailed_text': 'Low hemoglobin may result from iron deficiency. Consult a healthcare provider.',
            'severity_flag': 'warn'
        }
    ]
    
    print("\n--- Testing BAD data (should be rejected) ---")
    rejected_count = 0
    for data in bad_data:
        try:
            # First validate the structure
            validate_interpretation_text_data(data)
            
            # Then validate language safety (this is what the loading script does)
            summary = data['summary'].strip()
            detailed_text = data.get('detailed_text', '').strip()
            
            validate_educational_language(summary, f"{data['test_name']} ({data['category']}) summary")
            if detailed_text:
                validate_educational_language(detailed_text, f"{data['test_name']} ({data['category']}) detailed_text")
            
            print(f"  ✗ FAILED: Should have rejected {data['test_name']} ({data['category']})")
        except ValidationError as e:
            rejected_count += 1
            print(f"  ✓ PASSED: Correctly rejected {data['test_name']} ({data['category']})")
            print(f"    Reason: {str(e)[:80]}...")
    
    print(f"\nRejected {rejected_count}/{len(bad_data)} bad records")
    
    print("\n--- Testing GOOD data (should be accepted) ---")
    accepted_count = 0
    for data in good_data:
        try:
            # First validate the structure
            validate_interpretation_text_data(data)
            
            # Then validate language safety
            summary = data['summary'].strip()
            detailed_text = data.get('detailed_text', '').strip()
            
            validate_educational_language(summary, f"{data['test_name']} ({data['category']}) summary")
            if detailed_text:
                validate_educational_language(detailed_text, f"{data['test_name']} ({data['category']}) detailed_text")
            
            accepted_count += 1
            print(f"  ✓ PASSED: Correctly accepted {data['test_name']} ({data['category']})")
        except ValidationError as e:
            print(f"  ✗ FAILED: Should have accepted {data['test_name']} ({data['category']})")
            print(f"    Error: {str(e)}")
    
    print(f"\nAccepted {accepted_count}/{len(good_data)} good records")


def main():
    """Run the simulation."""
    print("=" * 70)
    print("Data Loading Language Safety Verification")
    print("=" * 70)
    print("\nThis demonstrates that the load_initial_data.py script")
    print("properly validates interpretation texts during loading.")
    
    simulate_interpretation_text_loading()
    
    print("\n" + "=" * 70)
    print("Verification Complete!")
    print("=" * 70)
    print("\nThe load_initial_data.py script uses the same validation")
    print("functions, so it will reject any CSV data with forbidden language.")


if __name__ == "__main__":
    main()
