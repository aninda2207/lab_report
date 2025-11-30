"""Verification script for the evaluation service."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Test, Unit, ReferenceRange, InterpretationText, TestUnit
from app.evaluation_service import EvaluationService
from decimal import Decimal


def setup_test_data(session):
    """Set up test data in the database."""
    # Create test
    test = Test(
        id=1,
        name="Glucose",
        short_name="GLU",
        description="Blood glucose test",
        body_system="Endocrine",
        is_popular=True
    )
    session.add(test)
    
    # Create units
    unit_mg_dl = Unit(
        id=1,
        name="milligrams per deciliter",
        symbol="mg/dL",
        conversion_factor_to_base=Decimal("1.0")
    )
    unit_mmol_l = Unit(
        id=2,
        name="millimoles per liter",
        symbol="mmol/L",
        conversion_factor_to_base=Decimal("0.0555")
    )
    session.add(unit_mg_dl)
    session.add(unit_mmol_l)
    
    # Create test-unit associations
    test_unit1 = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
    test_unit2 = TestUnit(test_id=1, unit_id=2, is_base_unit=False)
    session.add(test_unit1)
    session.add(test_unit2)
    
    # Create reference range
    ref_range = ReferenceRange(
        id=1,
        test_id=1,
        unit_id=1,
        min_value=Decimal("70.0"),
        max_value=Decimal("100.0"),
        population_tag="adult_general_fasting",
        source_reference="ABIM Laboratory Reference Ranges"
    )
    session.add(ref_range)
    
    # Create interpretation texts
    interp_low = InterpretationText(
        test_id=1,
        category="low",
        summary="Below typical fasting glucose range",
        detailed_text="Low blood glucose may indicate hypoglycemia.",
        severity_flag="warn"
    )
    interp_normal = InterpretationText(
        test_id=1,
        category="normal",
        summary="Within typical fasting glucose range",
        detailed_text="This result is within normal range.",
        severity_flag="info"
    )
    interp_high = InterpretationText(
        test_id=1,
        category="high",
        summary="Above typical fasting glucose range",
        detailed_text="Elevated glucose may indicate diabetes.",
        severity_flag="warn"
    )
    session.add(interp_low)
    session.add(interp_normal)
    session.add(interp_high)
    
    session.commit()


def print_result(result):
    """Pretty print evaluation result."""
    print("\n" + "="*60)
    print(f"Test: {result['test_name']}")
    print(f"User Value: {result['user_value']} {result['user_unit']}")
    print(f"Reference Range: {result['reference_range']['min_value']}-{result['reference_range']['max_value']} {result['reference_range']['unit']}")
    print(f"Population: {result['reference_range']['population_tag']}")
    print(f"Status: {result['status'].upper()} (Severity: {result['status_severity']})")
    print(f"\nInterpretation:")
    print(f"  Summary: {result['interpretation']['summary']}")
    if result['interpretation']['detailed_text']:
        print(f"  Details: {result['interpretation']['detailed_text']}")
    print(f"\nDisclaimer: {result['disclaimer']}")
    print("="*60)


def main():
    """Run verification tests."""
    # Create in-memory database
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Setup test data
    setup_test_data(session)
    
    # Create evaluation service
    service = EvaluationService(session)
    
    print("\n🧪 EVALUATION SERVICE VERIFICATION")
    print("="*60)
    
    # Test 1: Normal value
    print("\n📊 Test 1: Normal glucose value (85 mg/dL)")
    result1 = service.evaluate_value(
        test_id=1,
        value=85.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result1)
    assert result1['status'] == 'within'
    assert result1['status_severity'] == 'normal'
    print("✅ PASS: Normal value correctly classified")
    
    # Test 2: Low value
    print("\n📊 Test 2: Low glucose value (50 mg/dL)")
    result2 = service.evaluate_value(
        test_id=1,
        value=50.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result2)
    assert result2['status'] == 'below'
    assert result2['status_severity'] == 'mild'
    print("✅ PASS: Low value correctly classified")
    
    # Test 3: High value
    print("\n📊 Test 3: High glucose value (150 mg/dL)")
    result3 = service.evaluate_value(
        test_id=1,
        value=150.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result3)
    assert result3['status'] == 'above'
    assert result3['status_severity'] == 'mild'
    print("✅ PASS: High value correctly classified")
    
    # Test 4: Significantly low value
    print("\n📊 Test 4: Significantly low glucose value (30 mg/dL)")
    result4 = service.evaluate_value(
        test_id=1,
        value=30.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result4)
    assert result4['status'] == 'below'
    assert result4['status_severity'] == 'significant'
    print("✅ PASS: Significantly low value correctly classified")
    
    # Test 5: Unit conversion
    print("\n📊 Test 5: Value with unit conversion (4.7 mmol/L)")
    result5 = service.evaluate_value(
        test_id=1,
        value=4.7,
        unit_id=2,  # mmol/L
        population="adult_general_fasting"
    )
    print_result(result5)
    assert result5['user_unit'] == 'mmol/L'
    assert result5['status'] == 'within'
    print("✅ PASS: Unit conversion works correctly")
    
    # Test 6: Boundary values
    print("\n📊 Test 6: Boundary value at minimum (70 mg/dL)")
    result6 = service.evaluate_value(
        test_id=1,
        value=70.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result6)
    assert result6['status'] == 'within'
    print("✅ PASS: Minimum boundary correctly classified as within")
    
    print("\n📊 Test 7: Boundary value at maximum (100 mg/dL)")
    result7 = service.evaluate_value(
        test_id=1,
        value=100.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    print_result(result7)
    assert result7['status'] == 'within'
    print("✅ PASS: Maximum boundary correctly classified as within")
    
    print("\n" + "="*60)
    print("✅ ALL VERIFICATION TESTS PASSED!")
    print("="*60)
    
    session.close()


if __name__ == "__main__":
    main()
