"""Property-based tests for API input validation.

Feature: lab-test-interpreter, Property 4: Non-numeric input rejection
Validates: Requirements 2.3

This module uses property-based testing to verify that non-numeric input
is properly rejected by the API validation layer.
"""
import pytest
from hypothesis import given, strategies as st, assume
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.schemas import EvaluationRequest
from app.main import app


# Strategy for generating non-numeric strings
@st.composite
def non_numeric_strings(draw):
    """Generate strings that cannot be parsed as valid numbers.
    
    This includes:
    - Pure text strings
    - Special characters
    - Mixed alphanumeric
    - Empty strings
    - Whitespace
    - Invalid number formats
    """
    strategy = st.one_of(
        # Pure alphabetic strings
        st.text(alphabet=st.characters(whitelist_categories=('Lu', 'Ll')), min_size=1),
        # Alphanumeric mixed
        st.from_regex(r'[a-zA-Z]+[0-9]+[a-zA-Z]+', fullmatch=True),
        # Special characters
        st.text(alphabet='!@#$%^&*()[]{}|\\;:\'",<>?/', min_size=1),
        # Invalid number formats
        st.just('1.2.3'),
        st.just('--5'),
        st.just('++10'),
        st.just('1e'),
        st.just('e10'),
        st.just('NaN'),
        st.just('Infinity'),
        st.just('inf'),
        # Whitespace
        st.just('   '),
        st.just('\t\n'),
        # Mixed with spaces
        st.from_regex(r'[0-9]+ [a-zA-Z]+', fullmatch=True),
        st.from_regex(r'[a-zA-Z]+ [0-9]+', fullmatch=True),
    )
    return draw(strategy)


class TestNonNumericInputRejectionProperty:
    """Property-based tests for non-numeric input rejection.
    
    Feature: lab-test-interpreter, Property 4: Non-numeric input rejection
    Validates: Requirements 2.3
    """
    
    @given(non_numeric_strings())
    def test_pydantic_rejects_non_numeric_value(self, non_numeric_value):
        """Property: For any non-numeric string, EvaluationRequest validation should reject it.
        
        This tests the Pydantic model validation directly, ensuring that the
        'value' field only accepts valid numeric types.
        """
        # Assume the string is truly non-numeric (filter out edge cases that might parse)
        try:
            float(non_numeric_value)
            assume(False)  # Skip if it can be parsed as a float
        except (ValueError, TypeError):
            pass  # Good, it's non-numeric
        
        # Attempt to create an EvaluationRequest with non-numeric value
        with pytest.raises((ValidationError, TypeError)):
            EvaluationRequest(
                test_id=1,
                value=non_numeric_value,  # This should fail validation
                unit_id=1,
                population="adult_general"
            )
    
    @given(st.text(min_size=1).filter(lambda x: x.strip()))
    def test_api_rejects_non_numeric_value_in_json(self, non_numeric_value):
        """Property: For any non-numeric string in JSON, the API should reject the request.
        
        This tests the full API endpoint validation, ensuring that non-numeric
        values in the request body are rejected with appropriate error responses.
        """
        # Assume the string is truly non-numeric
        try:
            float(non_numeric_value)
            assume(False)  # Skip if it can be parsed as a float
        except (ValueError, TypeError):
            pass  # Good, it's non-numeric
        
        client = TestClient(app)
        
        # Send request with non-numeric value
        request_data = {
            "test_id": 1,
            "value": non_numeric_value,  # Non-numeric value
            "unit_id": 1,
            "population": "adult_general"
        }
        
        response = client.post("/api/evaluate", json=request_data)
        
        # Should return 422 Unprocessable Entity (Pydantic validation error)
        assert response.status_code == 422, (
            f"Expected 422 for non-numeric value '{non_numeric_value}', "
            f"got {response.status_code}"
        )
        
        # Response should contain validation error details
        error_data = response.json()
        assert "detail" in error_data, "Response should contain error details"
    
    @given(st.lists(st.text(min_size=1), min_size=1, max_size=1))
    def test_api_rejects_array_as_value(self, array_value):
        """Property: For any array/list value, the API should reject the request.
        
        Arrays are not valid numeric values and should be rejected.
        """
        client = TestClient(app)
        
        request_data = {
            "test_id": 1,
            "value": array_value,  # Array instead of number
            "unit_id": 1,
            "population": "adult_general"
        }
        
        response = client.post("/api/evaluate", json=request_data)
        
        # Should return 422 Unprocessable Entity
        assert response.status_code == 422, (
            f"Expected 422 for array value {array_value}, "
            f"got {response.status_code}"
        )
    
    @given(st.dictionaries(st.text(min_size=1), st.integers(), min_size=1, max_size=3))
    def test_api_rejects_object_as_value(self, object_value):
        """Property: For any object/dict value, the API should reject the request.
        
        Objects are not valid numeric values and should be rejected.
        """
        client = TestClient(app)
        
        request_data = {
            "test_id": 1,
            "value": object_value,  # Object instead of number
            "unit_id": 1,
            "population": "adult_general"
        }
        
        response = client.post("/api/evaluate", json=request_data)
        
        # Should return 422 Unprocessable Entity
        assert response.status_code == 422, (
            f"Expected 422 for object value {object_value}, "
            f"got {response.status_code}"
        )
    
    @given(st.none())
    def test_api_rejects_null_value(self, null_value):
        """Property: Null/None values should be rejected.
        
        The value field is required and cannot be null.
        """
        client = TestClient(app)
        
        request_data = {
            "test_id": 1,
            "value": null_value,  # null/None
            "unit_id": 1,
            "population": "adult_general"
        }
        
        response = client.post("/api/evaluate", json=request_data)
        
        # Should return 422 Unprocessable Entity
        assert response.status_code == 422, (
            f"Expected 422 for null value, got {response.status_code}"
        )
    



class TestValidNumericInputAcceptanceProperty:
    """Property-based tests to ensure valid numeric inputs ARE accepted.
    
    This is the complement to the rejection tests - we want to ensure
    that valid numeric values are not incorrectly rejected.
    """
    
    @given(st.floats(min_value=0.0, max_value=10000.0, allow_nan=False, allow_infinity=False))
    def test_pydantic_accepts_valid_positive_floats(self, valid_value):
        """Property: For any valid positive float, EvaluationRequest should accept it.
        
        This ensures we're not being too strict and rejecting valid inputs.
        """
        # Should not raise
        request = EvaluationRequest(
            test_id=1,
            value=valid_value,
            unit_id=1,
            population="adult_general"
        )
        
        assert request.value == valid_value
        assert isinstance(request.value, float)
    
    @given(st.integers(min_value=0, max_value=10000))
    def test_pydantic_accepts_valid_positive_integers(self, valid_value):
        """Property: For any valid positive integer, EvaluationRequest should accept it.
        
        Integers should be automatically converted to floats.
        """
        # Should not raise
        request = EvaluationRequest(
            test_id=1,
            value=valid_value,
            unit_id=1,
            population="adult_general"
        )
        
        assert request.value == float(valid_value)
        assert isinstance(request.value, float)
