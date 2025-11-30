"""Property-based tests for educational language compliance.

Feature: lab-test-interpreter, Property 13: Educational language compliance
Validates: Requirements 5.2, 5.3, 5.4

This module uses property-based testing to verify that interpretation texts
do not contain forbidden diagnostic or treatment language, ensuring the system
uses educational language only.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from app.validation import validate_educational_language, ValidationError


# Forbidden phrases from the validation module
FORBIDDEN_DIAGNOSTIC_PHRASES = [
    "you have", "you are diagnosed", "diagnosed with", "you suffer from",
    "your diagnosis", "this means you have", "you've been diagnosed"
]

FORBIDDEN_TREATMENT_PHRASES = [
    "take medication", "prescribe", "you should take", "start taking",
    "medication dosage", "drug therapy", "begin treatment with",
    "take this drug", "recommended dose"
]


# Hypothesis strategies for generating text

@st.composite
def text_with_forbidden_diagnostic_phrase(draw):
    """Generate text containing a forbidden diagnostic phrase."""
    phrase = draw(st.sampled_from(FORBIDDEN_DIAGNOSTIC_PHRASES))
    
    # Generate text before and after the phrase
    prefix = draw(st.text(
        min_size=0,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))
    ))
    suffix = draw(st.text(
        min_size=0,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))
    ))
    
    # Randomly vary the case of the phrase
    case_variant = draw(st.sampled_from([
        phrase.lower(),
        phrase.upper(),
        phrase.title(),
        phrase
    ]))
    
    text = f"{prefix} {case_variant} {suffix}".strip()
    
    # Ensure the text actually contains the phrase (case-insensitive)
    assume(phrase.lower() in text.lower())
    
    return text, phrase


@st.composite
def text_with_forbidden_treatment_phrase(draw):
    """Generate text containing a forbidden treatment phrase."""
    phrase = draw(st.sampled_from(FORBIDDEN_TREATMENT_PHRASES))
    
    # Generate text before and after the phrase
    prefix = draw(st.text(
        min_size=0,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))
    ))
    suffix = draw(st.text(
        min_size=0,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))
    ))
    
    # Randomly vary the case of the phrase
    case_variant = draw(st.sampled_from([
        phrase.lower(),
        phrase.upper(),
        phrase.title(),
        phrase
    ]))
    
    text = f"{prefix} {case_variant} {suffix}".strip()
    
    # Ensure the text actually contains the phrase (case-insensitive)
    assume(phrase.lower() in text.lower())
    
    return text, phrase


@st.composite
def valid_educational_text(draw):
    """Generate text that should pass educational language validation.
    
    This generates text that does not contain any forbidden phrases.
    """
    # Use common educational phrases
    educational_phrases = [
        "This value is below the typical reference range",
        "This value is above the typical reference range",
        "This value is within the typical reference range",
        "Elevated levels may indicate",
        "Low levels may result from",
        "Consult a healthcare provider for proper evaluation",
        "Lifestyle modifications may help",
        "Various factors can affect this test",
        "This test measures",
        "Common causes include",
        "Seek medical attention if",
        "Discuss these results with your doctor",
        "Further testing may be needed",
        "This is for educational purposes only"
    ]
    
    # Generate text using one or more educational phrases
    num_phrases = draw(st.integers(min_value=1, max_value=3))
    selected_phrases = draw(st.lists(
        st.sampled_from(educational_phrases),
        min_size=num_phrases,
        max_size=num_phrases
    ))
    
    text = ". ".join(selected_phrases) + "."
    
    # Ensure the text doesn't accidentally contain forbidden phrases
    text_lower = text.lower()
    for phrase in FORBIDDEN_DIAGNOSTIC_PHRASES + FORBIDDEN_TREATMENT_PHRASES:
        assume(phrase not in text_lower)
    
    return text


class TestEducationalLanguageComplianceProperty:
    """Property-based tests for educational language compliance."""
    
    @settings(max_examples=100, deadline=None)
    @given(data=text_with_forbidden_diagnostic_phrase())
    def test_property_13_diagnostic_language_rejected(self, data):
        """Property 13: Educational language compliance (diagnostic)
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any interpretation text containing forbidden diagnostic language
        (e.g., "you have", "diagnosed with"), the validation should reject it
        and raise a ValidationError.
        """
        text, phrase = data
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify the error message mentions forbidden diagnostic language
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message and "diagnostic" in error_message, (
            f"Error message should indicate forbidden diagnostic language was detected"
        )
        
        # Verify at least one diagnostic phrase is mentioned in the error
        # (The validation may detect a substring of the generated phrase)
        found_phrase = any(
            forbidden_phrase in error_message 
            for forbidden_phrase in FORBIDDEN_DIAGNOSTIC_PHRASES
        )
        assert found_phrase, (
            f"Error message should mention at least one forbidden diagnostic phrase"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(data=text_with_forbidden_treatment_phrase())
    def test_property_13_treatment_language_rejected(self, data):
        """Property 13: Educational language compliance (treatment)
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any interpretation text containing forbidden treatment language
        (e.g., "prescribe", "take medication"), the validation should reject it
        and raise a ValidationError.
        """
        text, phrase = data
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify the error message mentions forbidden treatment language
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message and "treatment" in error_message, (
            f"Error message should indicate forbidden treatment language was detected"
        )
        
        # Verify at least one treatment phrase is mentioned in the error
        # (The validation may detect a substring of the generated phrase)
        found_phrase = any(
            forbidden_phrase in error_message 
            for forbidden_phrase in FORBIDDEN_TREATMENT_PHRASES
        )
        assert found_phrase, (
            f"Error message should mention at least one forbidden treatment phrase"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(text=valid_educational_text())
    def test_property_13_valid_educational_language_accepted(self, text):
        """Property 13: Educational language compliance (valid text)
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any interpretation text that uses appropriate educational language
        without forbidden diagnostic or treatment phrases, the validation should
        accept it without raising an error.
        """
        # Should not raise any exception
        try:
            validate_educational_language(text, "test context")
        except ValidationError as e:
            pytest.fail(
                f"Valid educational text was incorrectly rejected: '{text[:100]}...'\n"
                f"Error: {str(e)}"
            )
    
    @settings(max_examples=100, deadline=None)
    @given(
        phrase=st.sampled_from(FORBIDDEN_DIAGNOSTIC_PHRASES),
        case_transform=st.sampled_from(['lower', 'upper', 'title', 'mixed'])
    )
    def test_property_13_case_insensitive_diagnostic_detection(self, phrase, case_transform):
        """Property 13: Case-insensitive diagnostic phrase detection
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any forbidden diagnostic phrase in any case variation (lowercase,
        uppercase, title case, mixed case), the validation should detect and
        reject it, ensuring case-insensitive detection.
        """
        # Transform the phrase based on the case_transform parameter
        if case_transform == 'lower':
            transformed_phrase = phrase.lower()
        elif case_transform == 'upper':
            transformed_phrase = phrase.upper()
        elif case_transform == 'title':
            transformed_phrase = phrase.title()
        else:  # mixed
            # Create mixed case by alternating
            transformed_phrase = ''.join(
                c.upper() if i % 2 == 0 else c.lower()
                for i, c in enumerate(phrase)
            )
        
        text = f"This test result shows that {transformed_phrase} a condition."
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify that the error indicates forbidden diagnostic language
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message and "diagnostic" in error_message, (
            f"Error should indicate forbidden diagnostic language was detected "
            f"even when phrase appears as '{transformed_phrase}'"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(
        phrase=st.sampled_from(FORBIDDEN_TREATMENT_PHRASES),
        case_transform=st.sampled_from(['lower', 'upper', 'title', 'mixed'])
    )
    def test_property_13_case_insensitive_treatment_detection(self, phrase, case_transform):
        """Property 13: Case-insensitive treatment phrase detection
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any forbidden treatment phrase in any case variation (lowercase,
        uppercase, title case, mixed case), the validation should detect and
        reject it, ensuring case-insensitive detection.
        """
        # Transform the phrase based on the case_transform parameter
        if case_transform == 'lower':
            transformed_phrase = phrase.lower()
        elif case_transform == 'upper':
            transformed_phrase = phrase.upper()
        elif case_transform == 'title':
            transformed_phrase = phrase.title()
        else:  # mixed
            # Create mixed case by alternating
            transformed_phrase = ''.join(
                c.upper() if i % 2 == 0 else c.lower()
                for i, c in enumerate(phrase)
            )
        
        text = f"For this condition, you should {transformed_phrase} as directed."
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify that the error indicates forbidden treatment language
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message and "treatment" in error_message, (
            f"Error should indicate forbidden treatment language was detected "
            f"even when phrase appears as '{transformed_phrase}'"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(
        diagnostic_phrase=st.sampled_from(FORBIDDEN_DIAGNOSTIC_PHRASES),
        treatment_phrase=st.sampled_from(FORBIDDEN_TREATMENT_PHRASES)
    )
    def test_property_13_multiple_forbidden_phrases_detected(self, diagnostic_phrase, treatment_phrase):
        """Property 13: Multiple forbidden phrases detected
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any text containing multiple forbidden phrases (both diagnostic and
        treatment), the validation should detect at least one and reject the text.
        """
        text = f"Based on this result, {diagnostic_phrase} a condition. You should {treatment_phrase}."
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify that forbidden language was detected (either diagnostic or treatment)
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message, (
            f"Error should indicate forbidden language was detected"
        )
        
        # Should detect either diagnostic or treatment language
        assert ("diagnostic" in error_message or "treatment" in error_message), (
            f"Error should indicate either diagnostic or treatment language was detected"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(st.just("") | st.just("   ") | st.just("\t\n") | st.none())
    def test_property_13_empty_or_none_text_accepted(self, text):
        """Property 13: Empty or None text is accepted
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any empty, whitespace-only, or None text, the validation should
        accept it without raising an error (as there's no content to validate).
        """
        # Should not raise any exception for empty/None text
        try:
            validate_educational_language(text, "test context")
        except ValidationError as e:
            pytest.fail(
                f"Empty or None text should be accepted, but got error: {str(e)}"
            )
    
    @settings(max_examples=100, deadline=None)
    @given(
        phrase=st.sampled_from(FORBIDDEN_DIAGNOSTIC_PHRASES + FORBIDDEN_TREATMENT_PHRASES),
        position=st.sampled_from(['start', 'middle', 'end'])
    )
    def test_property_13_forbidden_phrase_detected_at_any_position(self, phrase, position):
        """Property 13: Forbidden phrases detected at any position
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any forbidden phrase appearing at the start, middle, or end of the text,
        the validation should detect and reject it, ensuring position-independent
        detection.
        """
        if position == 'start':
            text = f"{phrase} and this indicates a medical condition."
        elif position == 'middle':
            text = f"This test result shows that {phrase} and requires attention."
        else:  # end
            text = f"Based on these findings, {phrase}."
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(text, "test context")
        
        # Verify that forbidden language was detected regardless of position
        error_message = str(exc_info.value).lower()
        assert "forbidden" in error_message, (
            f"Error should indicate forbidden language was detected "
            f"regardless of phrase position in text"
        )
    
    @settings(max_examples=100, deadline=None)
    @given(
        valid_text=valid_educational_text(),
        context=st.text(
            min_size=1,
            max_size=50,
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'))
        ).filter(lambda x: x.strip())
    )
    def test_property_13_context_parameter_preserved(self, valid_text, context):
        """Property 13: Context parameter is preserved in errors
        
        Feature: lab-test-interpreter, Property 13: Educational language compliance
        Validates: Requirements 5.2, 5.3, 5.4
        
        For any validation error, the context parameter (e.g., test name and category)
        should be included in the error message to help identify the source of the
        problematic text.
        """
        # This test verifies that valid text passes, and if we inject a forbidden phrase,
        # the context is preserved in the error message
        
        # First verify valid text passes
        try:
            validate_educational_language(valid_text, context)
        except ValidationError as e:
            pytest.fail(f"Valid text should pass: {str(e)}")
        
        # Now test with forbidden phrase to verify context is in error
        forbidden_text = f"{valid_text} However, you have a serious condition."
        
        with pytest.raises(ValidationError) as exc_info:
            validate_educational_language(forbidden_text, context)
        
        error_message = str(exc_info.value)
        assert context in error_message, (
            f"Error message should include context '{context}' to identify "
            f"the source of the problematic text"
        )
