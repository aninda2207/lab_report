"""Evaluation service for lab test results."""
from typing import Optional, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models import Test, Unit, ReferenceRange, InterpretationText
from app.unit_conversion_service import UnitConversionService


class EvaluationService:
    """Service for evaluating test values against reference ranges."""

    def __init__(self, db: Session):
        """Initialize the service with a database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
        self.unit_conversion_service = UnitConversionService(db)

    def classify_value(self, value: float, ref_range: ReferenceRange) -> str:
        """Classify a value as below, within, or above a reference range.
        
        Args:
            value: The numeric value to classify
            ref_range: The reference range object with min_value and max_value
            
        Returns:
            One of: "below", "within", or "above"
        """
        # Convert to Decimal for precise comparison
        value_decimal = Decimal(str(value))
        
        # Handle cases where min or max might be None
        # ref_range.min_value and max_value are already Decimal types from the database
        min_val = ref_range.min_value
        max_val = ref_range.max_value
        
        # Define a small epsilon for floating-point comparison tolerance
        # This handles precision issues when converting float -> Decimal
        # Use relative epsilon based on the magnitude of the values
        # 0.0001% relative tolerance (1e-6) is sufficient for medical lab values
        if min_val is not None:
            min_epsilon = abs(min_val) * Decimal("0.000001") if min_val != 0 else Decimal("0.000001")
            if value_decimal < (min_val - min_epsilon):
                return "below"
        
        if max_val is not None:
            max_epsilon = abs(max_val) * Decimal("0.000001") if max_val != 0 else Decimal("0.000001")
            if value_decimal > (max_val + max_epsilon):
                return "above"
        
        return "within"

    def get_interpretation(self, test_id: int, status: str) -> Optional[InterpretationText]:
        """Fetch the appropriate interpretation text for a test and status.
        
        Args:
            test_id: The ID of the test
            status: The classification status ("below", "within", or "above")
            
        Returns:
            InterpretationText object if found, None otherwise
        """
        # Map status to category
        category_map = {
            "below": "low",
            "within": "normal",
            "above": "high"
        }
        
        category = category_map.get(status)
        if category is None:
            return None
        
        # Query for interpretation text
        interpretation = (
            self.db.query(InterpretationText)
            .filter(
                InterpretationText.test_id == test_id,
                InterpretationText.category == category
            )
            .first()
        )
        
        return interpretation

    def _determine_severity(
        self, 
        value: float, 
        ref_range: ReferenceRange, 
        status: str
    ) -> str:
        """Determine severity based on distance from reference range.
        
        Args:
            value: The numeric value
            ref_range: The reference range object
            status: The classification status
            
        Returns:
            One of: "normal", "mild", or "significant"
        """
        if status == "within":
            return "normal"
        
        # Convert to Decimal for precise calculation
        value_decimal = Decimal(str(value))
        
        if status == "below" and ref_range.min_value is not None:
            min_val = Decimal(str(ref_range.min_value))
            # Calculate percentage below minimum
            if min_val != 0:
                distance_pct = abs((value_decimal - min_val) / min_val * 100)
            else:
                distance_pct = Decimal('100')
            
            # More than 50% below is significant
            if distance_pct > 50:
                return "significant"
            else:
                return "mild"
        
        elif status == "above" and ref_range.max_value is not None:
            max_val = Decimal(str(ref_range.max_value))
            # Calculate percentage above maximum
            if max_val != 0:
                distance_pct = abs((value_decimal - max_val) / max_val * 100)
            else:
                distance_pct = Decimal('100')
            
            # More than 50% above is significant
            if distance_pct > 50:
                return "significant"
            else:
                return "mild"
        
        return "mild"

    def evaluate_value(
        self,
        test_id: int,
        value: float,
        unit_id: int,
        population: str
    ) -> dict:
        """Evaluate a test value against reference ranges.
        
        This is the main method that orchestrates the evaluation process:
        1. Retrieve test and unit information
        2. Find appropriate reference range
        3. Convert value to reference range unit if needed
        4. Classify the value
        5. Determine severity
        6. Fetch interpretation text
        
        Args:
            test_id: The ID of the test
            value: The numeric test value
            unit_id: The ID of the unit for the value
            population: The population tag (e.g., "adult_general", "adult_male")
            
        Returns:
            Dictionary containing evaluation results
            
        Raises:
            ValueError: If test, unit, or reference range not found
        """
        # Retrieve test
        test = self.db.query(Test).filter(Test.id == test_id).first()
        if test is None:
            raise ValueError(f"Test with ID {test_id} not found")
        
        # Retrieve user's unit
        user_unit = self.db.query(Unit).filter(Unit.id == unit_id).first()
        if user_unit is None:
            raise ValueError(f"Unit with ID {unit_id} not found")
        
        # Find reference range for this test and population
        # First, try to find a range with the exact unit
        ref_range = (
            self.db.query(ReferenceRange)
            .filter(
                ReferenceRange.test_id == test_id,
                ReferenceRange.population_tag == population
            )
            .first()
        )
        
        if ref_range is None:
            raise ValueError(
                f"No reference range found for test {test.name}, population {population}"
            )
        
        # Get the reference range's unit
        ref_unit = self.db.query(Unit).filter(Unit.id == ref_range.unit_id).first()
        if ref_unit is None:
            raise ValueError(f"Reference range unit with ID {ref_range.unit_id} not found")
        
        # Convert value to reference range unit if needed
        converted_value = value
        if user_unit.id != ref_unit.id:
            converted_value = self.unit_conversion_service.convert(
                value, user_unit, ref_unit
            )
        
        # Classify the value
        status = self.classify_value(converted_value, ref_range)
        
        # Determine severity
        severity = self._determine_severity(converted_value, ref_range, status)
        
        # Get interpretation text
        interpretation = self.get_interpretation(test_id, status)
        
        # Prepare interpretation text
        summary = interpretation.summary if interpretation else "No interpretation available"
        detailed_text = interpretation.detailed_text if interpretation else None
        severity_flag = interpretation.severity_flag if interpretation else None
        
        # Add critical value warning for significant deviations (Requirement 5.5)
        # When a value is significantly outside common ranges (>50% outside),
        # include additional text advising consultation with healthcare provider
        if severity == "significant":
            critical_warning = (
                " This value is significantly outside the typical reference range. "
                "Please consult with a healthcare provider for proper evaluation and guidance."
            )
            
            # Append warning to detailed text
            if detailed_text:
                detailed_text = detailed_text + critical_warning
            else:
                detailed_text = critical_warning
            
            # Update severity flag to indicate critical value
            severity_flag = "critical_seek_help"
        
        # Build result dictionary
        result = {
            "test_name": test.name,
            "user_value": value,
            "user_unit": user_unit.symbol,
            "reference_range": {
                "min_value": float(ref_range.min_value) if ref_range.min_value is not None else None,
                "max_value": float(ref_range.max_value) if ref_range.max_value is not None else None,
                "unit": ref_unit.symbol,
                "population_tag": ref_range.population_tag,
                "source_reference": ref_range.source_reference
            },
            "status": status,
            "status_severity": severity,
            "interpretation": {
                "summary": summary,
                "detailed_text": detailed_text,
                "severity_flag": severity_flag
            },
            "disclaimer": (
                "This information is for educational purposes only and is not intended "
                "for medical diagnosis or treatment. Always consult with a qualified "
                "healthcare provider for proper evaluation and personalized medical advice."
            )
        }
        
        return result
