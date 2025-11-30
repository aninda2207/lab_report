"""Property-based tests for result display completeness.

Feature: lab-test-interpreter, Property 9: Result display completeness
Validates: Requirements 3.3, 3.4, 3.5

This module uses property-based testing to verify that every evaluation result
contains all required display fields: user value, unit, reference range (min/max),
population tag, and status indicator.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from app.database import Base
from app.models import Test, Unit, ReferenceRange, InterpretationText, TestUnit
from app.evaluation_service import EvaluationService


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


class TestResultDisplayCompletenessProperty:
    """Property-based tests for result display completeness.
    
    Feature: lab-test-interpreter, Property 9: Result display completeness
    Validates: Requirements 3.3, 3.4, 3.5
    """
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_result_contains_all_required_fields(self, params):
        """Property: For any evaluation result, all required display fields must be present.
        
        Required fields per Requirements 3.3, 3.4, 3.5:
        - user_value: The user's test value
        - user_unit: The unit for the user's value
        - reference_range: Object containing min_value, max_value, unit, population_tag
        - status: Classification (below, within, above)
        - test_name: Name of the test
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
            
            # Property: Result must be a dictionary
            assert isinstance(result, dict), (
                f"Result is not a dictionary (type: {type(result)})"
            )
            
            # Property: Result must contain user_value field (Requirement 3.3)
            assert "user_value" in result, (
                f"Result missing 'user_value' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert result["user_value"] is not None, (
                f"user_value is None for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(result["user_value"], (int, float)), (
                f"user_value is not numeric (type: {type(result['user_value'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Result must contain user_unit field (Requirement 3.3)
            assert "user_unit" in result, (
                f"Result missing 'user_unit' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert result["user_unit"], (
                f"user_unit is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(result["user_unit"], str), (
                f"user_unit is not a string (type: {type(result['user_unit'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Result must contain reference_range field (Requirement 3.3)
            assert "reference_range" in result, (
                f"Result missing 'reference_range' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert result["reference_range"] is not None, (
                f"reference_range is None for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(result["reference_range"], dict), (
                f"reference_range is not a dictionary (type: {type(result['reference_range'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: reference_range must contain min_value (Requirement 3.3)
            ref_range = result["reference_range"]
            assert "min_value" in ref_range, (
                f"reference_range missing 'min_value' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            # min_value can be None for some ranges, but the field must exist
            if ref_range["min_value"] is not None:
                assert isinstance(ref_range["min_value"], (int, float)), (
                    f"reference_range.min_value is not numeric (type: {type(ref_range['min_value'])}) for "
                    f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
                )
            
            # Property: reference_range must contain max_value (Requirement 3.3)
            assert "max_value" in ref_range, (
                f"reference_range missing 'max_value' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            # max_value can be None for some ranges, but the field must exist
            if ref_range["max_value"] is not None:
                assert isinstance(ref_range["max_value"], (int, float)), (
                    f"reference_range.max_value is not numeric (type: {type(ref_range['max_value'])}) for "
                    f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
                )
            
            # Property: reference_range must contain unit (Requirement 3.3)
            assert "unit" in ref_range, (
                f"reference_range missing 'unit' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert ref_range["unit"], (
                f"reference_range.unit is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(ref_range["unit"], str), (
                f"reference_range.unit is not a string (type: {type(ref_range['unit'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: reference_range must contain population_tag (Requirement 3.5)
            assert "population_tag" in ref_range, (
                f"reference_range missing 'population_tag' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert ref_range["population_tag"], (
                f"reference_range.population_tag is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(ref_range["population_tag"], str), (
                f"reference_range.population_tag is not a string (type: {type(ref_range['population_tag'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Result must contain status field (Requirement 3.4)
            assert "status" in result, (
                f"Result missing 'status' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert result["status"], (
                f"status is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(result["status"], str), (
                f"status is not a string (type: {type(result['status'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            # Status must be one of the valid values
            assert result["status"] in ["below", "within", "above"], (
                f"status has invalid value '{result['status']}' for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            
            # Property: Result must contain test_name field
            assert "test_name" in result, (
                f"Result missing 'test_name' field for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert result["test_name"], (
                f"test_name is empty for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
            assert isinstance(result["test_name"], str), (
                f"test_name is not a string (type: {type(result['test_name'])}) for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_user_value_matches_input(self, params):
        """Property: The user_value in the result must match the input value.
        
        This ensures that the user's original value is preserved and displayed
        correctly (Requirement 3.3).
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
            
            # Property: user_value must equal the input value
            assert result["user_value"] == value, (
                f"user_value {result['user_value']} does not match input value {value} for "
                f"test_id={test_id}, unit_id={unit_id}, population={population}"
            )
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_user_unit_matches_input_unit(self, params):
        """Property: The user_unit in the result must match the input unit.
        
        This ensures that the user's original unit is preserved and displayed
        correctly (Requirement 3.3).
        """
        test_id, value, unit_id, population = params
        
        with get_test_db_session() as db_session:
            evaluation_service = EvaluationService(db_session)
            
            # Get the expected unit symbol
            from app.models import Unit
            expected_unit = db_session.query(Unit).filter(Unit.id == unit_id).first()
            assert expected_unit is not None, f"Unit {unit_id} not found in test database"
            
            result = evaluation_service.evaluate_value(
                test_id=test_id,
                value=value,
                unit_id=unit_id,
                population=population
            )
            
            # Property: user_unit must match the input unit's symbol
            assert result["user_unit"] == expected_unit.symbol, (
                f"user_unit '{result['user_unit']}' does not match expected unit symbol "
                f"'{expected_unit.symbol}' for unit_id={unit_id}"
            )
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_population_tag_matches_input(self, params):
        """Property: The population_tag in the result must match the input population.
        
        This ensures that the correct reference range population is displayed
        (Requirement 3.5).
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
            
            # Property: population_tag must match the input population
            assert result["reference_range"]["population_tag"] == population, (
                f"population_tag '{result['reference_range']['population_tag']}' does not match "
                f"input population '{population}' for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}"
            )
    
    @given(
        st.sampled_from(["below", "within", "above"])
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_completeness_for_all_status_values(self, expected_status):
        """Property: All required fields must be present regardless of status.
        
        This ensures that low, normal, and high values all have complete
        display information (Requirements 3.3, 3.4, 3.5).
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
            
            # Property: All required fields must be present
            required_fields = ["user_value", "user_unit", "reference_range", "status", "test_name"]
            for field in required_fields:
                assert field in result, (
                    f"Required field '{field}' missing for status '{expected_status}'"
                )
                assert result[field] is not None, (
                    f"Required field '{field}' is None for status '{expected_status}'"
                )
            
            # Property: reference_range must have all required subfields
            ref_range_fields = ["min_value", "max_value", "unit", "population_tag"]
            for field in ref_range_fields:
                assert field in result["reference_range"], (
                    f"reference_range missing field '{field}' for status '{expected_status}'"
                )
    
    @given(valid_evaluation_params())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_reference_range_has_valid_bounds(self, params):
        """Property: Reference range must have at least one valid bound (min or max).
        
        While min_value or max_value can individually be None, at least one
        should be present for a meaningful reference range (Requirement 3.3).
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
            
            ref_range = result["reference_range"]
            
            # Property: At least one of min_value or max_value should be non-None
            # (In practice, most ranges have both, but the schema allows for one-sided ranges)
            has_min = ref_range["min_value"] is not None
            has_max = ref_range["max_value"] is not None
            
            assert has_min or has_max, (
                f"reference_range has neither min_value nor max_value for "
                f"test_id={test_id}, value={value}, unit_id={unit_id}, population={population}"
            )
