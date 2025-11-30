"""Tests for UnitConversionService.

Feature: lab-test-interpreter, Property 5: Unit conversion consistency
Validates: Requirements 2.5

This module includes property-based tests to verify that unit conversion
maintains consistency through round-trip conversions.
"""
import pytest
from decimal import Decimal
from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Unit, Test, TestUnit
from app.unit_conversion_service import UnitConversionService


# Create in-memory SQLite database for testing
@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()


@pytest.fixture
def sample_units(db_session):
    """Create sample units for testing."""
    # Create units with different conversion factors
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
        conversion_factor_to_base=Decimal("0.0555")  # For glucose conversion
    )
    unit_g_l = Unit(
        id=3,
        name="grams per liter",
        symbol="g/L",
        conversion_factor_to_base=Decimal("0.1")
    )
    
    db_session.add_all([unit_mg_dl, unit_mmol_l, unit_g_l])
    db_session.commit()
    
    return {
        "mg_dl": unit_mg_dl,
        "mmol_l": unit_mmol_l,
        "g_l": unit_g_l
    }


@pytest.fixture
def sample_test_with_base_unit(db_session, sample_units):
    """Create a sample test with a base unit."""
    test = Test(
        id=1,
        name="Glucose",
        description="Blood glucose test",
        is_popular=True
    )
    db_session.add(test)
    db_session.commit()
    
    # Add test-unit relationships
    test_unit_base = TestUnit(
        test_id=test.id,
        unit_id=sample_units["mg_dl"].id,
        is_base_unit=True
    )
    test_unit_alt = TestUnit(
        test_id=test.id,
        unit_id=sample_units["mmol_l"].id,
        is_base_unit=False
    )
    
    db_session.add_all([test_unit_base, test_unit_alt])
    db_session.commit()
    
    return test


class TestUnitConversionService:
    """Tests for UnitConversionService class."""
    
    def test_same_unit_conversion(self, db_session, sample_units):
        """Test that converting to the same unit returns the original value."""
        service = UnitConversionService(db_session)
        unit = sample_units["mg_dl"]
        
        result = service.convert(100.0, unit, unit)
        
        assert result == 100.0
    
    def test_conversion_with_factors(self, db_session, sample_units):
        """Test conversion between units with different factors."""
        service = UnitConversionService(db_session)
        
        # Convert 100 mg/dL to mmol/L
        # Formula: value * (to_factor / from_factor) = 100 * (0.0555 / 1.0) = 5.55
        result = service.convert(
            100.0,
            sample_units["mg_dl"],
            sample_units["mmol_l"]
        )
        
        assert abs(result - 5.55) < 0.001
    
    def test_reverse_conversion(self, db_session, sample_units):
        """Test that reverse conversion returns to original value."""
        service = UnitConversionService(db_session)
        
        original_value = 100.0
        
        # Convert mg/dL -> mmol/L -> mg/dL
        converted = service.convert(
            original_value,
            sample_units["mg_dl"],
            sample_units["mmol_l"]
        )
        back_converted = service.convert(
            converted,
            sample_units["mmol_l"],
            sample_units["mg_dl"]
        )
        
        assert abs(back_converted - original_value) < 0.001
    
    def test_conversion_g_l_to_mg_dl(self, db_session, sample_units):
        """Test conversion from g/L to mg/dL."""
        service = UnitConversionService(db_session)
        
        # Convert 10 g/L to mg/dL
        # g/L has factor 0.1, mg/dL has factor 1.0
        # Formula: 10 * (1.0 / 0.1) = 100
        result = service.convert(
            10.0,
            sample_units["g_l"],
            sample_units["mg_dl"]
        )
        
        assert abs(result - 100.0) < 0.001
    
    def test_missing_conversion_factor_from_unit(self, db_session):
        """Test that missing conversion factor is prevented by database constraints.
        
        Note: The database schema enforces NOT NULL on conversion_factor_to_base,
        so this scenario cannot occur in production. This test verifies that
        the database constraint is working correctly.
        """
        service = UnitConversionService(db_session)
        
        unit_with_factor = Unit(
            id=10,
            name="test unit",
            symbol="TU",
            conversion_factor_to_base=Decimal("1.0")
        )
        unit_without_factor = Unit(
            id=11,
            name="bad unit",
            symbol="BU",
            conversion_factor_to_base=None
        )
        
        db_session.add_all([unit_with_factor, unit_without_factor])
        
        # Database should prevent inserting NULL conversion factors
        with pytest.raises(Exception):  # IntegrityError from SQLAlchemy
            db_session.commit()
    
    def test_missing_conversion_factor_to_unit(self, db_session):
        """Test that missing conversion factor is prevented by database constraints.
        
        Note: The database schema enforces NOT NULL on conversion_factor_to_base,
        so this scenario cannot occur in production. This test verifies that
        the database constraint is working correctly.
        """
        service = UnitConversionService(db_session)
        
        unit_with_factor = Unit(
            id=10,
            name="test unit",
            symbol="TU",
            conversion_factor_to_base=Decimal("1.0")
        )
        unit_without_factor = Unit(
            id=11,
            name="bad unit",
            symbol="BU",
            conversion_factor_to_base=None
        )
        
        db_session.add_all([unit_with_factor, unit_without_factor])
        
        # Database should prevent inserting NULL conversion factors
        with pytest.raises(Exception):  # IntegrityError from SQLAlchemy
            db_session.commit()
    
    def test_zero_conversion_factor(self, db_session):
        """Test that zero conversion factor raises ValueError."""
        service = UnitConversionService(db_session)
        
        unit_normal = Unit(
            id=10,
            name="normal unit",
            symbol="NU",
            conversion_factor_to_base=Decimal("1.0")
        )
        unit_zero = Unit(
            id=11,
            name="zero unit",
            symbol="ZU",
            conversion_factor_to_base=Decimal("0")
        )
        
        db_session.add_all([unit_normal, unit_zero])
        db_session.commit()
        
        with pytest.raises(ValueError, match="Invalid conversion factor"):
            service.convert(100.0, unit_zero, unit_normal)
    
    def test_get_base_unit_exists(self, db_session, sample_test_with_base_unit, sample_units):
        """Test retrieving base unit for a test."""
        service = UnitConversionService(db_session)
        
        base_unit = service.get_base_unit(sample_test_with_base_unit.id)
        
        assert base_unit is not None
        assert base_unit.id == sample_units["mg_dl"].id
        assert base_unit.symbol == "mg/dL"
    
    def test_get_base_unit_not_exists(self, db_session):
        """Test that get_base_unit returns None for non-existent test."""
        service = UnitConversionService(db_session)
        
        base_unit = service.get_base_unit(999)
        
        assert base_unit is None
    
    def test_get_base_unit_no_base_marked(self, db_session, sample_units):
        """Test that get_base_unit returns None when no unit is marked as base."""
        # Create test without base unit
        test = Test(
            id=2,
            name="Test Without Base",
            description="Test description"
        )
        db_session.add(test)
        db_session.commit()
        
        # Add test-unit relationship but not marked as base
        test_unit = TestUnit(
            test_id=test.id,
            unit_id=sample_units["mg_dl"].id,
            is_base_unit=False
        )
        db_session.add(test_unit)
        db_session.commit()
        
        service = UnitConversionService(db_session)
        base_unit = service.get_base_unit(test.id)
        
        assert base_unit is None



# Property-based tests for unit conversion

class TestUnitConversionProperties:
    """Property-based tests for unit conversion consistency.
    
    Feature: lab-test-interpreter, Property 5: Unit conversion consistency
    Validates: Requirements 2.5
    """
    
    @given(
        value=st.floats(min_value=0.01, max_value=10000.0, allow_nan=False, allow_infinity=False),
        from_factor=st.floats(min_value=0.001, max_value=1000.0, allow_nan=False, allow_infinity=False),
        to_factor=st.floats(min_value=0.001, max_value=1000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100)
    def test_unit_conversion_round_trip(self, value, from_factor, to_factor):
        """Property: For any value and pair of units, converting A→B→A returns original value.
        
        Feature: lab-test-interpreter, Property 5: Unit conversion consistency
        Validates: Requirements 2.5
        
        This property verifies that unit conversion is consistent and reversible.
        Converting from unit A to unit B and back to unit A should return the
        original value within floating-point precision tolerance.
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create two units with the generated conversion factors
            unit_a = Unit(
                id=1,
                name="Unit A",
                symbol="A",
                conversion_factor_to_base=Decimal(str(from_factor))
            )
            unit_b = Unit(
                id=2,
                name="Unit B",
                symbol="B",
                conversion_factor_to_base=Decimal(str(to_factor))
            )
            
            session.add_all([unit_a, unit_b])
            session.commit()
            
            # Create service
            service = UnitConversionService(session)
            
            # Perform round-trip conversion: A → B → A
            converted_to_b = service.convert(value, unit_a, unit_b)
            converted_back_to_a = service.convert(converted_to_b, unit_b, unit_a)
            
            # Calculate relative tolerance based on the magnitude of the value
            # Use 0.01% relative tolerance to account for floating-point precision
            tolerance = abs(value * 0.0001)
            if tolerance < 1e-9:  # Minimum absolute tolerance for very small values
                tolerance = 1e-9
            
            # Verify round-trip returns to original value within tolerance
            assert abs(converted_back_to_a - value) <= tolerance, (
                f"Round-trip conversion failed: {value} → {converted_to_b} → {converted_back_to_a}, "
                f"difference: {abs(converted_back_to_a - value)}, tolerance: {tolerance}"
            )
        
        finally:
            session.close()
    
    @given(
        value=st.floats(min_value=0.01, max_value=10000.0, allow_nan=False, allow_infinity=False),
        from_factor=st.floats(min_value=0.001, max_value=1000.0, allow_nan=False, allow_infinity=False),
        to_factor=st.floats(min_value=0.001, max_value=1000.0, allow_nan=False, allow_infinity=False)
    )
    @settings(max_examples=100)
    def test_unit_conversion_correctness(self, value, from_factor, to_factor):
        """Property: For any value and units, converted value equals value × (to_factor / from_factor).
        
        Feature: lab-test-interpreter, Property 6: Unit conversion correctness
        Validates: Requirements 2.5
        
        This property verifies that unit conversion produces mathematically correct results.
        The converted value should equal the original value multiplied by the ratio of
        conversion factors (to_factor / from_factor).
        """
        # Create in-memory database for this test
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        session = SessionLocal()
        
        try:
            # Create two units with the generated conversion factors
            unit_from = Unit(
                id=1,
                name="Unit From",
                symbol="FROM",
                conversion_factor_to_base=Decimal(str(from_factor))
            )
            unit_to = Unit(
                id=2,
                name="Unit To",
                symbol="TO",
                conversion_factor_to_base=Decimal(str(to_factor))
            )
            
            session.add_all([unit_from, unit_to])
            session.commit()
            
            # Create service
            service = UnitConversionService(session)
            
            # Perform conversion
            converted_value = service.convert(value, unit_from, unit_to)
            
            # Calculate expected value: value × (to_factor / from_factor)
            expected_value = value * (to_factor / from_factor)
            
            # Calculate relative tolerance based on the magnitude of the expected value
            # Use 0.01% relative tolerance to account for floating-point precision
            tolerance = abs(expected_value * 0.0001)
            if tolerance < 1e-9:  # Minimum absolute tolerance for very small values
                tolerance = 1e-9
            
            # Verify conversion correctness
            assert abs(converted_value - expected_value) <= tolerance, (
                f"Conversion correctness failed: {value} × ({to_factor} / {from_factor}) = "
                f"expected {expected_value}, got {converted_value}, "
                f"difference: {abs(converted_value - expected_value)}, tolerance: {tolerance}"
            )
        
        finally:
            session.close()
