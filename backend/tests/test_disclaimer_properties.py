"""Property-based tests for disclaimer presence in evaluation results.

Feature: lab-test-interpreter, Property 12: Disclaimer presence
Validates: Requirements 5.1

This module uses property-based testing to verify that every evaluation result
includes a disclaimer stating the information is educational only and not for diagnosis.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from app.database import Base
from app.models import Test, Unit, ReferenceRange, InterpretationText, TestUnit
from app.evaluation_service import EvaluationService
from app.schemas import DISCLAIMER_TEXT
from fastapi.testclient import TestClient
from app.main import app


@contextmanager
def get_test_db_session():
    """Context manager for creating a test database session with sample data."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Create sample test data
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
    unit_mgdl = Unit(id=1, name="milligrams per deciliter", symbol="mg/dL", conversion_factor_to_base=1.0)
    unit_mmol = Unit(id=2, name="millimoles per liter", symbol="mmol/L", conversion_factor_to_base=18.0)
    session.add_all([unit_mgdl, unit_mmol])
    
    # Create test-unit associations
    test_unit1 = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
    test_unit2 = TestUnit(test_id=1, unit_id=2, is_base_unit=False)
    session.add_all([test_unit1, test_unit2])
    
    # Create reference ranges for different populations
    ref_range_general = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=70.0,
        max_value=100.0,
        population_tag="adult_general",
        source_reference="ABIM"
    )
    ref_range_male = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=70.0,
        max_value=100.0,
        population_tag="adult_male",
        source_reference="ABIM"
    )
    ref_range_female = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=70.0,
        max_value=100.0,
        population_tag="adult_female",
        source_reference="ABIM"
    )
    ref_range_pediatric = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=60.0,
        max_value=100.0,
        population_tag="pediatric",
        source_reference="ACCP"
    )
    session.add_all([ref_range_general, ref_range_male, ref_range_female, ref_range_pediatric])
    
    # Create interpretation texts
    interp_low = InterpretationText(
        test_id=1,
        category="low",
        summary="Blood glucose is below the typical reference range.",
        detailed_text="Low blood glucose (hypoglycemia) may indicate various conditions.",
        severity_flag="warn"
    )
    interp_normal = InterpretationText(
        test_id=1,
        category="normal",
        summary="Blood glucose is within the typical reference range.",
        detailed_text="This indicates normal glucose metabolism.",
        severity_flag="info"
    )
    interp_high = InterpretationText(
        test_id=1,
        category="high",
        summary="Blood glucose is above the typical reference range.",
        detailed_text="Elevated blood glucose (hyperglycemia) may indicate various conditions.",
        severity_flag="warn"
    )
    session.add_all([interp_low, interp_normal, interp_high])
    
    session.commit()
    
    try:
        yield session
    finally:
        session.close()


# Strategy for generating valid test evaluation parameters
@st.composite
def valid_evaluation_params(draw):
    """Generate valid parameters for test evaluation.
    
    Returns a tuple of (test_id, value, unit_id, population) that should
    produce a valid evaluation result.
    """
    # Use test_id 1 (Glucose) which exists in our test database
    test_id = 1
    
    # Generate a reasonable test value (positive float)
    value = draw(st.floats(min_value=0.1, max_value=1000.0, allow_nan=False, allow_infinity=False))
    
    # Use unit_id 1 or 2 (mg/dL or mmol/L for glucose)
    unit_id = draw(st.sampled_from([1, 2]))
    
    # Use standard population tags that exist in our test data
    population = draw(st.sampled_from([
        "adult_general",
        "adult_male", 
        "adult_female",
        "pediatric"
    ]))
    
    return test_id, value, unit_id, population


class TestDisclaimerPresenceProperty:
    """Property-based tests for disclaimer presence in evaluation results.
    
    Feature: lab-test-interpreter, Property 12: Disclaimer presence
    Validates: Requirements 5.1
    """
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_evaluation_service_always_includes_disclaimer(self, params):
        """Property: For any valid evaluation, the result must include a disclaimer.
        
        This tests the EvaluationService directly to ensure that every evaluation
        result contains the required disclaimer text.
        """
        test_id, value, unit_id, population = params
        
        with get_test_db_session() as db_session:
            evaluation_service = EvaluationService(db_session)
            
            result = evaluation_service.evaluate_value(
                test_id=test_id,
                value=value,
                unit_id=unit_id,
                population=population
            )
            
            # Property: Result must contain a 'disclaimer' field
            assert "disclaimer" in result, (
                f"Evaluation result missing 'disclaimer' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Disclaimer must not be empty
            assert result["disclaimer"], (
                f"Disclaimer is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Disclaimer must be a string
            assert isinstance(result["disclaimer"], str), (
                f"Disclaimer is not a string (type: {type(result['disclaimer'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Disclaimer must contain key educational phrases
            disclaimer_lower = result["disclaimer"].lower()
            assert "educational" in disclaimer_lower, (
                f"Disclaimer missing 'educational' keyword for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Disclaimer must indicate it's not for diagnosis
            assert any(phrase in disclaimer_lower for phrase in [
                "not intended for", "not for diagnosis", "not a substitute"
            ]), (
                f"Disclaimer missing 'not for diagnosis' language for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Disclaimer must advise consulting healthcare provider
            assert any(phrase in disclaimer_lower for phrase in [
                "consult", "healthcare provider", "medical advice"
            ]), (
                f"Disclaimer missing 'consult healthcare provider' language for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
    
    @given(
        st.sampled_from(["below", "within", "above"])
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_disclaimer_present_regardless_of_status(self, expected_status):
        """Property: Disclaimer must be present regardless of value classification.
        
        This ensures that low, normal, and high values all receive disclaimers.
        """
        with get_test_db_session() as db_session:
            evaluation_service = EvaluationService(db_session)
            
            # Adjust value to force specific status
            # Reference range for adult_general is 70-100 mg/dL
            if expected_status == "below":
                test_value = 50.0  # Below range
            elif expected_status == "within":
                test_value = 85.0  # Within range
            else:  # above
                test_value = 150.0  # Above range
            
            result = evaluation_service.evaluate_value(
                test_id=1,
                value=test_value,
                unit_id=1,
                population="adult_general"
            )
            
            # Verify we got the expected status
            assert result["status"] == expected_status, (
                f"Expected status '{expected_status}' but got '{result['status']}' "
                f"for value {test_value}"
            )
            
            # Property: Disclaimer must be present
            assert "disclaimer" in result, (
                f"Disclaimer missing for status '{expected_status}'"
            )
            assert result["disclaimer"], (
                f"Disclaimer empty for status '{expected_status}'"
            )
            assert result["disclaimer"] == DISCLAIMER_TEXT, (
                f"Disclaimer text incorrect for status '{expected_status}'"
            )
    
    @given(st.sampled_from(["normal", "mild", "significant"]))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_disclaimer_present_regardless_of_severity(self, expected_severity):
        """Property: Disclaimer must be present regardless of severity level.
        
        This ensures that normal, mild, and significant deviations all receive disclaimers.
        """
        with get_test_db_session() as db_session:
            evaluation_service = EvaluationService(db_session)
            
            # Adjust value to force specific severity
            # Reference range for adult_general is 70-100 mg/dL
            if expected_severity == "normal":
                test_value = 85.0  # Within range -> normal severity
            elif expected_severity == "mild":
                test_value = 110.0  # Slightly above (10% above max) -> mild
            else:  # significant
                test_value = 200.0  # Far above (100% above max) -> significant
            
            result = evaluation_service.evaluate_value(
                test_id=1,
                value=test_value,
                unit_id=1,
                population="adult_general"
            )
            
            # Verify we got the expected severity
            assert result["status_severity"] == expected_severity, (
                f"Expected severity '{expected_severity}' but got '{result['status_severity']}' "
                f"for value {test_value}"
            )
            
            # Property: Disclaimer must be present
            assert "disclaimer" in result, (
                f"Disclaimer missing for severity '{expected_severity}'"
            )
            assert result["disclaimer"], (
                f"Disclaimer empty for severity '{expected_severity}'"
            )
            assert result["disclaimer"] == DISCLAIMER_TEXT, (
                f"Disclaimer text incorrect for severity '{expected_severity}'"
            )


class TestDisclaimerContentProperty:
    """Property-based tests for disclaimer content quality.
    
    These tests verify that the disclaimer text itself meets requirements.
    """
    
    def test_disclaimer_constant_meets_requirements(self):
        """Property: The DISCLAIMER_TEXT constant must meet all content requirements.
        
        This is a single test (not property-based) that verifies the disclaimer
        constant itself is properly formatted.
        """
        # Property: Disclaimer must not be empty
        assert DISCLAIMER_TEXT, "DISCLAIMER_TEXT constant is empty"
        
        # Property: Disclaimer must be a string
        assert isinstance(DISCLAIMER_TEXT, str), (
            f"DISCLAIMER_TEXT is not a string (type: {type(DISCLAIMER_TEXT)})"
        )
        
        # Property: Disclaimer must contain key educational phrases
        disclaimer_lower = DISCLAIMER_TEXT.lower()
        
        assert "educational" in disclaimer_lower, (
            "DISCLAIMER_TEXT missing 'educational' keyword"
        )
        
        # Property: Disclaimer must indicate it's not for diagnosis
        assert any(phrase in disclaimer_lower for phrase in [
            "not intended for", "not for diagnosis", "not a substitute"
        ]), (
            "DISCLAIMER_TEXT missing 'not for diagnosis' language"
        )
        
        # Property: Disclaimer must advise consulting healthcare provider
        assert any(phrase in disclaimer_lower for phrase in [
            "consult", "healthcare provider", "medical advice"
        ]), (
            "DISCLAIMER_TEXT missing 'consult healthcare provider' language"
        )
        
        # Property: Disclaimer should be reasonably long (not just a token phrase)
        assert len(DISCLAIMER_TEXT) >= 50, (
            f"DISCLAIMER_TEXT is too short ({len(DISCLAIMER_TEXT)} chars). "
            "It should be a comprehensive disclaimer."
        )
        
        # Property: Disclaimer should not contain diagnostic language
        forbidden_phrases = ["you have", "diagnosed with", "you are", "prescribe", "take medication"]
        for phrase in forbidden_phrases:
            assert phrase not in disclaimer_lower, (
                f"DISCLAIMER_TEXT contains forbidden diagnostic phrase: '{phrase}'"
            )
