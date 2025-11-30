"""Pydantic models for API request/response validation."""
from typing import Optional, List
from pydantic import BaseModel, Field, validator


# Disclaimer text constant
DISCLAIMER_TEXT = (
    "This information is for educational purposes only and is not intended "
    "for medical diagnosis or treatment. Always consult with a qualified "
    "healthcare provider for proper evaluation and personalized medical advice."
)


class UnitInfo(BaseModel):
    """Unit information model."""
    id: int
    name: str
    symbol: str
    is_base_unit: bool = False

    class Config:
        from_attributes = True


class TestSummary(BaseModel):
    """Summary information for a test (used in lists)."""
    id: int
    name: str
    short_name: Optional[str] = None
    body_system: Optional[str] = None
    is_popular: bool = False

    class Config:
        from_attributes = True


class TestDetail(BaseModel):
    """Detailed test information including valid units."""
    id: int
    name: str
    short_name: Optional[str] = None
    description: Optional[str] = None
    body_system: Optional[str] = None
    notes_general: Optional[str] = None
    valid_units: List[UnitInfo] = []
    common_populations: List[str] = []

    class Config:
        from_attributes = True


class EvaluationRequest(BaseModel):
    """Request model for test value evaluation."""
    test_id: int = Field(..., description="ID of the test to evaluate")
    value: float = Field(..., description="Test value to evaluate")
    unit_id: int = Field(..., description="ID of the unit for the value")
    population: str = Field(
        default="adult_general",
        description="Population tag for reference range selection"
    )

    @validator('value')
    def value_must_be_positive(cls, v):
        """Validate that value is non-negative."""
        if v < 0:
            raise ValueError('Value must be non-negative')
        return v

    @validator('test_id', 'unit_id')
    def ids_must_be_positive(cls, v):
        """Validate that IDs are positive integers."""
        if v <= 0:
            raise ValueError('ID must be a positive integer')
        return v


class ReferenceRangeInfo(BaseModel):
    """Reference range information."""
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    unit: str
    population_tag: str
    source_reference: Optional[str] = None

    class Config:
        from_attributes = True


class InterpretationInfo(BaseModel):
    """Interpretation text information."""
    summary: str
    detailed_text: Optional[str] = None
    severity_flag: Optional[str] = None

    class Config:
        from_attributes = True


class EvaluationResult(BaseModel):
    """Result of test value evaluation."""
    test_name: str
    user_value: float
    user_unit: str
    reference_range: ReferenceRangeInfo
    status: str = Field(..., description="Classification: below, within, or above")
    status_severity: str = Field(..., description="Severity: normal, mild, or significant")
    interpretation: InterpretationInfo
    disclaimer: str = DISCLAIMER_TEXT

    class Config:
        from_attributes = True
