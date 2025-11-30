"""Tests for the evaluation service."""
import pytest
from decimal import Decimal
from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Test, Unit, ReferenceRange, InterpretationText, TestUnit
from app.evaluation_service import EvaluationService


# Create in-memory SQLite database for testing
@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Add test data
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
    
    yield session
    
    session.close()


def test_classify_value_below(db_session):
    """Test classification of value below range."""
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    status = service.classify_value(50.0, ref_range)
    assert status == "below"


def test_classify_value_within(db_session):
    """Test classification of value within range."""
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    status = service.classify_value(85.0, ref_range)
    assert status == "within"


def test_classify_value_above(db_session):
    """Test classification of value above range."""
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    status = service.classify_value(150.0, ref_range)
    assert status == "above"


def test_classify_value_at_boundaries(db_session):
    """Test classification at exact boundaries."""
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    # At minimum boundary
    status_min = service.classify_value(70.0, ref_range)
    assert status_min == "within"
    
    # At maximum boundary
    status_max = service.classify_value(100.0, ref_range)
    assert status_max == "within"


def test_get_interpretation(db_session):
    """Test fetching interpretation text."""
    service = EvaluationService(db_session)
    
    # Test low interpretation
    interp_low = service.get_interpretation(1, "below")
    assert interp_low is not None
    assert interp_low.category == "low"
    assert "Below typical" in interp_low.summary
    
    # Test normal interpretation
    interp_normal = service.get_interpretation(1, "within")
    assert interp_normal is not None
    assert interp_normal.category == "normal"
    
    # Test high interpretation
    interp_high = service.get_interpretation(1, "above")
    assert interp_high is not None
    assert interp_high.category == "high"


def test_evaluate_value_within_range(db_session):
    """Test full evaluation with value within range."""
    service = EvaluationService(db_session)
    
    result = service.evaluate_value(
        test_id=1,
        value=85.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    assert result["test_name"] == "Glucose"
    assert result["user_value"] == 85.0
    assert result["user_unit"] == "mg/dL"
    assert result["status"] == "within"
    assert result["status_severity"] == "normal"
    assert result["reference_range"]["min_value"] == 70.0
    assert result["reference_range"]["max_value"] == 100.0
    assert "educational purposes only" in result["disclaimer"]


def test_evaluate_value_below_range(db_session):
    """Test evaluation with value below range."""
    service = EvaluationService(db_session)
    
    result = service.evaluate_value(
        test_id=1,
        value=50.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    assert result["status"] == "below"
    assert result["status_severity"] == "mild"
    assert result["interpretation"]["summary"] == "Below typical fasting glucose range"


def test_evaluate_value_above_range(db_session):
    """Test evaluation with value above range."""
    service = EvaluationService(db_session)
    
    result = service.evaluate_value(
        test_id=1,
        value=150.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    assert result["status"] == "above"
    assert result["status_severity"] == "mild"


def test_evaluate_value_significantly_below(db_session):
    """Test evaluation with value significantly below range."""
    service = EvaluationService(db_session)
    
    # 30 is more than 50% below min of 70
    result = service.evaluate_value(
        test_id=1,
        value=30.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    assert result["status"] == "below"
    assert result["status_severity"] == "significant"


def test_evaluate_value_significantly_above(db_session):
    """Test evaluation with value significantly above range."""
    service = EvaluationService(db_session)
    
    # 200 is more than 50% above max of 100
    result = service.evaluate_value(
        test_id=1,
        value=200.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    assert result["status"] == "above"
    assert result["status_severity"] == "significant"


def test_evaluate_value_with_unit_conversion(db_session):
    """Test evaluation with unit conversion."""
    service = EvaluationService(db_session)
    
    # 4.7 mmol/L should convert to ~85 mg/dL (within range)
    result = service.evaluate_value(
        test_id=1,
        value=4.7,
        unit_id=2,  # mmol/L
        population="adult_general_fasting"
    )
    
    assert result["user_value"] == 4.7
    assert result["user_unit"] == "mmol/L"
    assert result["status"] == "within"


def test_evaluate_value_invalid_test(db_session):
    """Test evaluation with invalid test ID."""
    service = EvaluationService(db_session)
    
    with pytest.raises(ValueError, match="Test with ID 999 not found"):
        service.evaluate_value(
            test_id=999,
            value=85.0,
            unit_id=1,
            population="adult_general_fasting"
        )


def test_evaluate_value_invalid_unit(db_session):
    """Test evaluation with invalid unit ID."""
    service = EvaluationService(db_session)
    
    with pytest.raises(ValueError, match="Unit with ID 999 not found"):
        service.evaluate_value(
            test_id=1,
            value=85.0,
            unit_id=999,
            population="adult_general_fasting"
        )


def test_evaluate_value_invalid_population(db_session):
    """Test evaluation with invalid population tag."""
    service = EvaluationService(db_session)
    
    with pytest.raises(ValueError, match="No reference range found"):
        service.evaluate_value(
            test_id=1,
            value=85.0,
            unit_id=1,
            population="invalid_population"
        )


def test_critical_value_warning_below_range(db_session):
    """Test that critical values below range include healthcare consultation warning.
    
    Requirements: 5.5 - Critical value warning for extreme values
    """
    service = EvaluationService(db_session)
    
    # Value significantly below range (30 is more than 50% below min of 70)
    result = service.evaluate_value(
        test_id=1,
        value=30.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    # Verify status and severity
    assert result["status"] == "below"
    assert result["status_severity"] == "significant"
    
    # Verify critical warning is present in interpretation
    interpretation_text = (
        result["interpretation"]["summary"] + " " + 
        (result["interpretation"]["detailed_text"] or "")
    ).lower()
    
    # Check for healthcare consultation keywords
    assert any(
        keyword in interpretation_text
        for keyword in ["consult", "healthcare provider", "doctor", "physician"]
    ), f"Expected healthcare consultation warning in interpretation: {interpretation_text}"
    
    # Verify severity flag is set to critical
    assert result["interpretation"]["severity_flag"] == "critical_seek_help"


def test_critical_value_warning_above_range(db_session):
    """Test that critical values above range include healthcare consultation warning.
    
    Requirements: 5.5 - Critical value warning for extreme values
    """
    service = EvaluationService(db_session)
    
    # Value significantly above range (200 is more than 50% above max of 100)
    result = service.evaluate_value(
        test_id=1,
        value=200.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    # Verify status and severity
    assert result["status"] == "above"
    assert result["status_severity"] == "significant"
    
    # Verify critical warning is present in interpretation
    interpretation_text = (
        result["interpretation"]["summary"] + " " + 
        (result["interpretation"]["detailed_text"] or "")
    ).lower()
    
    # Check for healthcare consultation keywords
    assert any(
        keyword in interpretation_text
        for keyword in ["consult", "healthcare provider", "doctor", "physician"]
    ), f"Expected healthcare consultation warning in interpretation: {interpretation_text}"
    
    # Verify severity flag is set to critical
    assert result["interpretation"]["severity_flag"] == "critical_seek_help"


def test_mild_value_no_critical_warning(db_session):
    """Test that mildly out-of-range values do not trigger critical warning.
    
    Requirements: 5.5 - Critical value warning for extreme values
    """
    service = EvaluationService(db_session)
    
    # Value mildly below range (60 is less than 50% below min of 70)
    result = service.evaluate_value(
        test_id=1,
        value=60.0,
        unit_id=1,
        population="adult_general_fasting"
    )
    
    # Verify status and severity
    assert result["status"] == "below"
    assert result["status_severity"] == "mild"
    
    # Verify severity flag is NOT critical
    assert result["interpretation"]["severity_flag"] != "critical_seek_help"


def test_classification_at_exact_minimum_boundary(db_session):
    """Test classification when value equals minimum boundary.
    
    Requirements: 3.2 - Value classification correctness
    """
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    # Test at exact minimum (70.0)
    status = service.classify_value(70.0, ref_range)
    assert status == "within", "Value at minimum boundary should be classified as 'within'"


def test_classification_at_exact_maximum_boundary(db_session):
    """Test classification when value equals maximum boundary.
    
    Requirements: 3.2 - Value classification correctness
    """
    service = EvaluationService(db_session)
    ref_range = db_session.query(ReferenceRange).first()
    
    # Test at exact maximum (100.0)
    status = service.classify_value(100.0, ref_range)
    assert status == "within", "Value at maximum boundary should be classified as 'within'"


def test_interpretation_text_for_low_category(db_session):
    """Test retrieval of interpretation text for low category.
    
    Requirements: 4.2 - Low value interpretation
    """
    service = EvaluationService(db_session)
    
    interpretation = service.get_interpretation(1, "below")
    
    assert interpretation is not None
    assert interpretation.category == "low"
    assert "Below typical" in interpretation.summary
    assert interpretation.detailed_text is not None


def test_interpretation_text_for_normal_category(db_session):
    """Test retrieval of interpretation text for normal category.
    
    Requirements: 4.4 - Normal value interpretation
    """
    service = EvaluationService(db_session)
    
    interpretation = service.get_interpretation(1, "within")
    
    assert interpretation is not None
    assert interpretation.category == "normal"
    assert "Within typical" in interpretation.summary


def test_interpretation_text_for_high_category(db_session):
    """Test retrieval of interpretation text for high category.
    
    Requirements: 4.3 - High value interpretation
    """
    service = EvaluationService(db_session)
    
    interpretation = service.get_interpretation(1, "above")
    
    assert interpretation is not None
    assert interpretation.category == "high"
    assert "Above typical" in interpretation.summary
    assert interpretation.detailed_text is not None



# Property-based tests for value classification

class TestValueClassificationProperties:
    """Property-based tests for value classification correctness.
    
    Feature: lab-test-interpreter, Property 8: Value classification correctness
    Validates: Requirements 3.2
    """
    
    @given(
        value=st.floats(min_value=0.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
        min_value=st.floats(min_value=1.0, max_value=5000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=5001.0, max_value=10000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_value_classification_correctness(self, value, min_value, max_value):
        """Property: For any value and reference range, classification should be correct.
        
        Feature: lab-test-interpreter, Property 8: Value classification correctness
        Validates: Requirements 3.2
        
        This property verifies that value classification correctly determines whether
        a value is below, within, or above a reference range:
        - "below" if value < min
        - "within" if min ≤ value ≤ max
        - "above" if value > max
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                description="Test description"
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            session.commit()
            
            # Convert to Decimal to match what the service does
            min_decimal = Decimal(str(min_value))
            max_decimal = Decimal(str(max_value))
            
            # Create a reference range with the generated min and max values
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=min_decimal,
                max_value=max_decimal,
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Classify the value
            status = service.classify_value(value, ref_range)
            
            # Verify classification correctness using the same conversion the service uses
            # The service converts the value to Decimal for comparison
            value_decimal = Decimal(str(value))
            
            # Calculate epsilon tolerance used in classify_value (0.0001% relative tolerance)
            min_epsilon = abs(min_decimal) * Decimal("0.000001") if min_decimal != 0 else Decimal("0.000001")
            max_epsilon = abs(max_decimal) * Decimal("0.000001") if max_decimal != 0 else Decimal("0.000001")
            
            # Check classification accounting for epsilon tolerance
            if value_decimal < (min_decimal - min_epsilon):
                assert status == "below", (
                    f"Expected 'below' for value {value_decimal} < min {min_decimal} - epsilon, got '{status}'"
                )
            elif value_decimal > (max_decimal + max_epsilon):
                assert status == "above", (
                    f"Expected 'above' for value {value_decimal} > max {max_decimal} + epsilon, got '{status}'"
                )
            else:
                assert status == "within", (
                    f"Expected 'within' for value {value_decimal} in [{min_decimal}, {max_decimal}] with epsilon, got '{status}'"
                )
        
        finally:
            session.close()
    
    @given(
        min_value=st.floats(min_value=1.0, max_value=5000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=5001.0, max_value=10000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_boundary_values_are_within(self, min_value, max_value):
        """Property: Values at or very close to boundaries should be classified as 'within'.
        
        Feature: lab-test-interpreter, Property 8: Value classification correctness
        Validates: Requirements 3.2
        
        This property verifies that boundary values (at or very close to min or max) are
        correctly classified as "within" the range due to epsilon tolerance, not "below" or "above".
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                description="Test description"
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            session.commit()
            
            # Convert to Decimal first to ensure exact representation
            min_decimal = Decimal(str(min_value))
            max_decimal = Decimal(str(max_value))
            
            # Create a reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=min_decimal,
                max_value=max_decimal,
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Test value at minimum boundary - use the original float value
            # The epsilon tolerance in classify_value should handle precision issues
            status_at_min = service.classify_value(min_value, ref_range)
            assert status_at_min == "within", (
                f"Expected 'within' for value at min boundary {min_value}, got '{status_at_min}'"
            )
            
            # Test value at maximum boundary - use the original float value
            status_at_max = service.classify_value(max_value, ref_range)
            assert status_at_max == "within", (
                f"Expected 'within' for value at max boundary {max_value}, got '{status_at_max}'"
            )
        
        finally:
            session.close()
    
    @given(
        min_value=st.floats(min_value=100.0, max_value=5000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=5001.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
        epsilon_multiplier=st.floats(min_value=2.0, max_value=100.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_just_outside_boundaries(self, min_value, max_value, epsilon_multiplier):
        """Property: Values clearly outside boundaries should be classified correctly.
        
        Feature: lab-test-interpreter, Property 8: Value classification correctness
        Validates: Requirements 3.2
        
        This property verifies that values clearly outside the range boundaries
        (beyond the epsilon tolerance) are correctly classified as "below" or "above", not "within".
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                description="Test description"
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            session.commit()
            
            # Create a reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal(str(min_value)),
                max_value=Decimal(str(max_value)),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Calculate epsilon used in classify_value (0.0001% relative tolerance)
            min_epsilon = abs(min_value) * 0.000001 if min_value != 0 else 0.000001
            max_epsilon = abs(max_value) * 0.000001 if max_value != 0 else 0.000001
            
            # Test value clearly below minimum (beyond epsilon tolerance)
            value_below = min_value - (min_epsilon * epsilon_multiplier)
            if value_below >= 0:  # Only test if value is non-negative
                status_below = service.classify_value(value_below, ref_range)
                assert status_below == "below", (
                    f"Expected 'below' for value {value_below} < min {min_value}, got '{status_below}'"
                )
            
            # Test value clearly above maximum (beyond epsilon tolerance)
            value_above = max_value + (max_epsilon * epsilon_multiplier)
            status_above = service.classify_value(value_above, ref_range)
            assert status_above == "above", (
                f"Expected 'above' for value {value_above} > max {max_value}, got '{status_above}'"
            )
        
        finally:
            session.close()


class TestInterpretationCategoryMatching:
    """Property-based tests for interpretation category matching.
    
    Feature: lab-test-interpreter, Property 11: Interpretation category matching
    Validates: Requirements 4.2, 4.3, 4.4
    """
    
    @given(
        value=st.floats(min_value=0.0, max_value=10000.0, allow_nan=False, allow_infinity=False),
        min_value=st.floats(min_value=100.0, max_value=5000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=5001.0, max_value=10000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_interpretation_category_matches_classification(self, value, min_value, max_value):
        """Property: For any evaluation result, interpretation category matches value classification.
        
        Feature: lab-test-interpreter, Property 11: Interpretation category matching
        Validates: Requirements 4.2, 4.3, 4.4
        
        This property verifies that the interpretation text category correctly matches
        the value classification:
        - "low" interpretation for "below" status
        - "normal" interpretation for "within" status
        - "high" interpretation for "above" status
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                short_name="TST",
                description="Test description",
                body_system="Test System",
                is_popular=True
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            
            # Create test-unit association
            test_unit = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
            session.add(test_unit)
            
            # Create reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal(str(min_value)),
                max_value=Decimal(str(max_value)),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            
            # Create interpretation texts for all categories
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Evaluate the value
            result = service.evaluate_value(
                test_id=1,
                value=value,
                unit_id=1,
                population="test_population"
            )
            
            # Verify that interpretation category matches classification
            status = result["status"]
            interpretation_summary = result["interpretation"]["summary"]
            
            # Map status to expected interpretation category
            expected_category_map = {
                "below": "low",
                "within": "normal",
                "above": "high"
            }
            
            expected_category = expected_category_map[status]
            
            # Verify the interpretation matches the expected category
            # We check this by verifying the summary matches what we expect
            if expected_category == "low":
                assert "Below typical range" in interpretation_summary, (
                    f"Expected 'low' interpretation for status '{status}', "
                    f"but got summary: '{interpretation_summary}'"
                )
            elif expected_category == "normal":
                assert "Within typical range" in interpretation_summary, (
                    f"Expected 'normal' interpretation for status '{status}', "
                    f"but got summary: '{interpretation_summary}'"
                )
            elif expected_category == "high":
                assert "Above typical range" in interpretation_summary, (
                    f"Expected 'high' interpretation for status '{status}', "
                    f"but got summary: '{interpretation_summary}'"
                )
            
            # Also verify by querying the interpretation directly
            interpretation = service.get_interpretation(1, status)
            assert interpretation is not None, (
                f"No interpretation found for status '{status}'"
            )
            assert interpretation.category == expected_category, (
                f"Interpretation category '{interpretation.category}' does not match "
                f"expected category '{expected_category}' for status '{status}'"
            )
        
        finally:
            session.close()
    
    @given(
        status=st.sampled_from(["below", "within", "above"])
    )
    @settings(max_examples=100, deadline=None)
    def test_get_interpretation_returns_correct_category(self, status):
        """Property: For any status, get_interpretation returns the correct category.
        
        Feature: lab-test-interpreter, Property 11: Interpretation category matching
        Validates: Requirements 4.2, 4.3, 4.4
        
        This property verifies that the get_interpretation method correctly maps
        status values to interpretation categories:
        - "below" -> "low"
        - "within" -> "normal"
        - "above" -> "high"
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                description="Test description"
            )
            session.add(test)
            
            # Create interpretation texts for all categories
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Get interpretation for the status
            interpretation = service.get_interpretation(1, status)
            
            # Verify interpretation is not None
            assert interpretation is not None, (
                f"No interpretation found for status '{status}'"
            )
            
            # Map status to expected category
            expected_category_map = {
                "below": "low",
                "within": "normal",
                "above": "high"
            }
            
            expected_category = expected_category_map[status]
            
            # Verify the category matches
            assert interpretation.category == expected_category, (
                f"For status '{status}', expected category '{expected_category}', "
                f"but got '{interpretation.category}'"
            )
        
        finally:
            session.close()
    
    @given(
        value_below=st.floats(min_value=0.0, max_value=99.0, allow_nan=False, allow_infinity=False),
        value_within=st.floats(min_value=100.0, max_value=200.0, allow_nan=False, allow_infinity=False),
        value_above=st.floats(min_value=201.0, max_value=10000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_all_three_categories_match_correctly(self, value_below, value_within, value_above):
        """Property: All three value classifications return correct interpretation categories.
        
        Feature: lab-test-interpreter, Property 11: Interpretation category matching
        Validates: Requirements 4.2, 4.3, 4.4
        
        This property verifies that for a fixed reference range, values below, within,
        and above the range all receive the correct interpretation category.
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                short_name="TST",
                description="Test description",
                body_system="Test System",
                is_popular=True
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            
            # Create test-unit association
            test_unit = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
            session.add(test_unit)
            
            # Create reference range with fixed boundaries
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal("100.0"),
                max_value=Decimal("200.0"),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            
            # Create interpretation texts for all categories
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Create service
            service = EvaluationService(session)
            
            # Test value below range
            result_below = service.evaluate_value(
                test_id=1,
                value=value_below,
                unit_id=1,
                population="test_population"
            )
            assert result_below["status"] == "below", (
                f"Expected status 'below' for value {value_below}, got '{result_below['status']}'"
            )
            assert "Below typical range" in result_below["interpretation"]["summary"], (
                f"Expected 'low' interpretation for 'below' status, "
                f"got: '{result_below['interpretation']['summary']}'"
            )
            
            # Test value within range
            result_within = service.evaluate_value(
                test_id=1,
                value=value_within,
                unit_id=1,
                population="test_population"
            )
            assert result_within["status"] == "within", (
                f"Expected status 'within' for value {value_within}, got '{result_within['status']}'"
            )
            assert "Within typical range" in result_within["interpretation"]["summary"], (
                f"Expected 'normal' interpretation for 'within' status, "
                f"got: '{result_within['interpretation']['summary']}'"
            )
            
            # Test value above range
            result_above = service.evaluate_value(
                test_id=1,
                value=value_above,
                unit_id=1,
                population="test_population"
            )
            assert result_above["status"] == "above", (
                f"Expected status 'above' for value {value_above}, got '{result_above['status']}'"
            )
            assert "Above typical range" in result_above["interpretation"]["summary"], (
                f"Expected 'high' interpretation for 'above' status, "
                f"got: '{result_above['interpretation']['summary']}'"
            )
        
        finally:
            session.close()



class TestCriticalValueWarning:
    """Property-based tests for critical value warning.
    
    Feature: lab-test-interpreter, Property 14: Critical value warning
    Validates: Requirements 5.5
    """
    
    @given(
        min_value=st.floats(min_value=100.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=1001.0, max_value=2000.0, allow_nan=False, allow_infinity=False),
        percentage_outside=st.floats(min_value=51.0, max_value=200.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_critical_value_below_includes_warning(self, min_value, max_value, percentage_outside):
        """Property: For any value more than 50% below min, result includes healthcare consultation warning.
        
        Feature: lab-test-interpreter, Property 14: Critical value warning
        Validates: Requirements 5.5
        
        This property verifies that when a value is significantly below the reference range
        (more than 50% below minimum), the evaluation result includes additional text
        advising the user to consult a healthcare provider.
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                short_name="TST",
                description="Test description",
                body_system="Test System",
                is_popular=True
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            
            # Create test-unit association
            test_unit = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
            session.add(test_unit)
            
            # Create reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal(str(min_value)),
                max_value=Decimal(str(max_value)),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            
            # Create interpretation texts
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Calculate a value that is more than 50% below minimum
            # If min_value is 100 and we want 60% below, value = 100 - (100 * 0.60) = 40
            distance = min_value * (percentage_outside / 100.0)
            critical_value = min_value - distance
            
            # Ensure value is non-negative
            if critical_value < 0:
                critical_value = 0.0
            
            # Create service
            service = EvaluationService(session)
            
            # Evaluate the critical value
            result = service.evaluate_value(
                test_id=1,
                value=critical_value,
                unit_id=1,
                population="test_population"
            )
            
            # Verify the value is classified as significantly below
            assert result["status"] == "below", (
                f"Expected status 'below' for critical value {critical_value} < min {min_value}, "
                f"got '{result['status']}'"
            )
            assert result["status_severity"] == "significant", (
                f"Expected severity 'significant' for value {critical_value} "
                f"which is {percentage_outside}% below min {min_value}, "
                f"got '{result['status_severity']}'"
            )
            
            # Verify that the result includes warning text about consulting healthcare provider
            # Check in interpretation detailed_text or summary
            interpretation_text = (
                result["interpretation"]["summary"] + " " + 
                (result["interpretation"]["detailed_text"] or "")
            ).lower()
            
            # Check for healthcare consultation keywords
            has_consultation_warning = any(
                keyword in interpretation_text
                for keyword in [
                    "consult", "healthcare provider", "doctor", "physician",
                    "medical professional", "seek help", "contact"
                ]
            )
            
            assert has_consultation_warning, (
                f"Expected healthcare consultation warning for critical value {critical_value} "
                f"({percentage_outside}% below min {min_value}), but interpretation text does not "
                f"contain consultation advice: '{interpretation_text}'"
            )
        
        finally:
            session.close()
    
    @given(
        min_value=st.floats(min_value=100.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=1001.0, max_value=2000.0, allow_nan=False, allow_infinity=False),
        percentage_outside=st.floats(min_value=51.0, max_value=200.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_critical_value_above_includes_warning(self, min_value, max_value, percentage_outside):
        """Property: For any value more than 50% above max, result includes healthcare consultation warning.
        
        Feature: lab-test-interpreter, Property 14: Critical value warning
        Validates: Requirements 5.5
        
        This property verifies that when a value is significantly above the reference range
        (more than 50% above maximum), the evaluation result includes additional text
        advising the user to consult a healthcare provider.
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                short_name="TST",
                description="Test description",
                body_system="Test System",
                is_popular=True
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            
            # Create test-unit association
            test_unit = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
            session.add(test_unit)
            
            # Create reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal(str(min_value)),
                max_value=Decimal(str(max_value)),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            
            # Create interpretation texts
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Calculate a value that is more than 50% above maximum
            # If max_value is 2000 and we want 60% above, value = 2000 + (2000 * 0.60) = 3200
            distance = max_value * (percentage_outside / 100.0)
            critical_value = max_value + distance
            
            # Create service
            service = EvaluationService(session)
            
            # Evaluate the critical value
            result = service.evaluate_value(
                test_id=1,
                value=critical_value,
                unit_id=1,
                population="test_population"
            )
            
            # Verify the value is classified as significantly above
            assert result["status"] == "above", (
                f"Expected status 'above' for critical value {critical_value} > max {max_value}, "
                f"got '{result['status']}'"
            )
            assert result["status_severity"] == "significant", (
                f"Expected severity 'significant' for value {critical_value} "
                f"which is {percentage_outside}% above max {max_value}, "
                f"got '{result['status_severity']}'"
            )
            
            # Verify that the result includes warning text about consulting healthcare provider
            # Check in interpretation detailed_text or summary
            interpretation_text = (
                result["interpretation"]["summary"] + " " + 
                (result["interpretation"]["detailed_text"] or "")
            ).lower()
            
            # Check for healthcare consultation keywords
            has_consultation_warning = any(
                keyword in interpretation_text
                for keyword in [
                    "consult", "healthcare provider", "doctor", "physician",
                    "medical professional", "seek help", "contact"
                ]
            )
            
            assert has_consultation_warning, (
                f"Expected healthcare consultation warning for critical value {critical_value} "
                f"({percentage_outside}% above max {max_value}), but interpretation text does not "
                f"contain consultation advice: '{interpretation_text}'"
            )
        
        finally:
            session.close()
    
    @given(
        min_value=st.floats(min_value=100.0, max_value=1000.0, allow_nan=False, allow_infinity=False),
        max_value=st.floats(min_value=1001.0, max_value=2000.0, allow_nan=False, allow_infinity=False),
        percentage_outside=st.floats(min_value=1.0, max_value=49.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100, deadline=None)
    def test_mild_values_may_not_require_warning(self, min_value, max_value, percentage_outside):
        """Property: For values less than 50% outside range, warning is not strictly required.
        
        Feature: lab-test-interpreter, Property 14: Critical value warning
        Validates: Requirements 5.5
        
        This property verifies that when a value is only mildly outside the reference range
        (less than 50% outside), the system correctly classifies it as "mild" severity.
        The warning text is not strictly required for mild values, though it may still be present.
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create a test
            test = Test(
                id=1,
                name="Test",
                short_name="TST",
                description="Test description",
                body_system="Test System",
                is_popular=True
            )
            session.add(test)
            
            # Create a unit
            unit = Unit(
                id=1,
                name="Test Unit",
                symbol="TU",
                conversion_factor_to_base=Decimal("1.0")
            )
            session.add(unit)
            
            # Create test-unit association
            test_unit = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
            session.add(test_unit)
            
            # Create reference range
            ref_range = ReferenceRange(
                id=1,
                test_id=1,
                unit_id=1,
                min_value=Decimal(str(min_value)),
                max_value=Decimal(str(max_value)),
                population_tag="test_population",
                source_reference="Test source"
            )
            session.add(ref_range)
            
            # Create interpretation texts
            interp_low = InterpretationText(
                test_id=1,
                category="low",
                summary="Below typical range",
                detailed_text="Low values may indicate certain conditions.",
                severity_flag="warn"
            )
            interp_normal = InterpretationText(
                test_id=1,
                category="normal",
                summary="Within typical range",
                detailed_text="This result is within normal range.",
                severity_flag="info"
            )
            interp_high = InterpretationText(
                test_id=1,
                category="high",
                summary="Above typical range",
                detailed_text="Elevated values may indicate certain conditions.",
                severity_flag="warn"
            )
            session.add(interp_low)
            session.add(interp_normal)
            session.add(interp_high)
            
            session.commit()
            
            # Calculate a value that is less than 50% below minimum
            distance = min_value * (percentage_outside / 100.0)
            mild_value = min_value - distance
            
            # Ensure value is non-negative
            if mild_value < 0:
                mild_value = 0.0
            
            # Create service
            service = EvaluationService(session)
            
            # Evaluate the mild value
            result = service.evaluate_value(
                test_id=1,
                value=mild_value,
                unit_id=1,
                population="test_population"
            )
            
            # Verify the value is classified as mildly below (not significant)
            assert result["status"] == "below", (
                f"Expected status 'below' for mild value {mild_value} < min {min_value}, "
                f"got '{result['status']}'"
            )
            assert result["status_severity"] == "mild", (
                f"Expected severity 'mild' for value {mild_value} "
                f"which is only {percentage_outside}% below min {min_value}, "
                f"got '{result['status_severity']}'"
            )
        
        finally:
            session.close()
