"""Unit conversion service for lab test values."""
from typing import Optional
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models import Unit, TestUnit


class UnitConversionService:
    """Service for converting test values between different units."""

    def __init__(self, db: Session):
        """Initialize the service with a database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def convert(self, value: float, from_unit: Unit, to_unit: Unit) -> float:
        """Convert a value from one unit to another using conversion factors.
        
        The conversion works by:
        1. Converting from source unit to base unit (divide by from_unit's conversion factor)
        2. Converting from base unit to target unit (multiply by to_unit's conversion factor)
        
        Args:
            value: The numeric value to convert
            from_unit: The source unit object
            to_unit: The target unit object
            
        Returns:
            The converted value as a float
            
        Raises:
            ValueError: If conversion factors are missing or invalid
        """
        # Handle same unit conversion (edge case)
        if from_unit.id == to_unit.id:
            return value
        
        # Validate conversion factors exist
        if from_unit.conversion_factor_to_base is None:
            raise ValueError(f"Missing conversion factor for unit: {from_unit.symbol}")
        if to_unit.conversion_factor_to_base is None:
            raise ValueError(f"Missing conversion factor for unit: {to_unit.symbol}")
        
        # Convert to Decimal for precision
        value_decimal = Decimal(str(value))
        from_factor = Decimal(str(from_unit.conversion_factor_to_base))
        to_factor = Decimal(str(to_unit.conversion_factor_to_base))
        
        # Validate conversion factors are not zero
        if from_factor == 0:
            raise ValueError(f"Invalid conversion factor (zero) for unit: {from_unit.symbol}")
        if to_factor == 0:
            raise ValueError(f"Invalid conversion factor (zero) for unit: {to_unit.symbol}")
        
        # Convert: value_in_base = value / from_factor
        # Then: value_in_target = value_in_base * to_factor
        # Simplified: value * (to_factor / from_factor)
        converted_value = value_decimal * (to_factor / from_factor)
        
        return float(converted_value)

    def get_base_unit(self, test_id: int) -> Optional[Unit]:
        """Retrieve the base unit for a specific test.
        
        Args:
            test_id: The ID of the test
            
        Returns:
            The base Unit object if found, None otherwise
        """
        # Query for the test_unit relationship where is_base_unit is True
        test_unit = (
            self.db.query(TestUnit)
            .filter(TestUnit.test_id == test_id, TestUnit.is_base_unit == True)
            .first()
        )
        
        if test_unit is None:
            return None
        
        # Return the associated unit
        return test_unit.unit
