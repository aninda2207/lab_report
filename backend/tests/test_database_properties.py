"""Property-based tests for database integrity and reference range operations.

Feature: lab-test-interpreter
This module contains property-based tests using Hypothesis to verify:
- Property 16: Reference range associations
- Property 18: Multiple reference ranges support  
- Property 7: Reference range retrieval accuracy
"""
import pytest
from decimal import Decimal
from contextlib import contextmanager
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Test, Unit, ReferenceRange, TestUnit
from app.evaluation_service import EvaluationService


@contextmanager
def get_test_db_session():
    """Context manager for creating a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.close()


# Hypothesis strategies for generating test data
@st.composite
def valid_test_strategy(draw):
    """Generate a valid Test object."""
    test_id = draw(st.integers(min_value=1, max_value=1000))
    name = draw(st.text(min_size=3, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters=' ')))
    short_name = draw(st.text(min_size=2, max_size=10, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))))
    description = draw(st.text(min_size=10, max_size=200))
    body_system = draw(st.sampled_from(['Hematology', 'Chemistry', 'Endocrinology', 'Immunology']))
    is_popular = draw(st.booleans())
    
    return Test(
        id=test_id,
        name=name.strip(),
        short_name=short_name,
        description=description,
        body_system=body_system,
        is_popular=is_popular
    )


@st.composite
def valid_unit_strategy(draw):
    """Generate a valid Unit object."""
    unit_id = draw(st.integers(min_value=1, max_value=1000))
    name = draw(st.text(min_size=3, max_size=30))
    symbol = draw(st.text(min_size=1, max_size=10, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters='/')))
    # Conversion factor should be positive and reasonable
    conversion_factor = draw(st.decimals(min_value=Decimal('0.001'), max_value=Decimal('1000'), places=10))
    
    return Unit(
        id=unit_id,
        name=name,
        symbol=symbol,
        conversion_factor_to_base=conversion_factor
    )


@st.composite
def valid_population_tag_strategy(draw):
    """Generate a valid population tag."""
    return draw(st.sampled_from([
        'adult_general',
        'adult_male',
        'adult_female',
        'pediatric',
        'elderly',
        'pregnant'
    ]))


@st.composite
def valid_reference_range_strategy(draw, test_id, unit_id):
    """Generate a valid ReferenceRange object."""
    range_id = draw(st.integers(min_value=1, max_value=10000))
    # Generate min and max values ensuring min < max
    min_value = draw(st.decimals(min_value=Decimal('0.1'), max_value=Decimal('500'), places=6))
    max_value = draw(st.decimals(min_value=min_value + Decimal('0.1'), max_value=Decimal('1000'), places=6))
    population_tag = draw(valid_population_tag_strategy())
    source_reference = draw(st.text(min_size=5, max_size=100))
    
    return ReferenceRange(
        id=range_id,
        test_id=test_id,
        unit_id=unit_id,
        min_value=min_value,
        max_value=max_value,
        population_tag=population_tag,
        source_reference=source_reference
    )


class TestDatabaseProperties:
    """Property-based tests for database integrity."""
    
    @settings(max_examples=100)
    @given(
        test=valid_test_strategy(),
        unit=valid_unit_strategy(),
        population_tag=valid_population_tag_strategy()
    )
    def test_property_16_reference_range_associations(self, test, unit, population_tag):
        """Property 16: Reference range associations
        
        Feature: lab-test-interpreter, Property 16: Reference range associations
        Validates: Requirements 7.3, 7.4, 7.5
        
        For any reference range retrieved from the database, it should have valid 
        foreign key associations to a test, a unit, and include a non-empty population tag.
        """
        with get_test_db_session() as db_session:
            # Add test and unit to database
            db_session.add(test)
            db_session.add(unit)
            db_session.commit()
            
            # Create reference range with valid associations
            ref_range = ReferenceRange(
                test_id=test.id,
                unit_id=unit.id,
                min_value=Decimal('10.0'),
                max_value=Decimal('100.0'),
                population_tag=population_tag,
                source_reference="Test source"
            )
            
            db_session.add(ref_range)
            db_session.commit()
            
            # Retrieve the reference range
            retrieved_range = db_session.query(ReferenceRange).filter(
                ReferenceRange.id == ref_range.id
            ).first()
            
            # Verify associations
            assert retrieved_range is not None, "Reference range should be retrievable"
            assert retrieved_range.test_id == test.id, "Should have valid test_id foreign key"
            assert retrieved_range.unit_id == unit.id, "Should have valid unit_id foreign key"
            assert retrieved_range.population_tag is not None, "Should have population_tag"
            assert len(retrieved_range.population_tag) > 0, "Population tag should be non-empty"
            
            # Verify foreign key relationships work
            assert retrieved_range.test is not None, "Should be able to access related test"
            assert retrieved_range.test.id == test.id, "Related test should match"
            assert retrieved_range.unit is not None, "Should be able to access related unit"
            assert retrieved_range.unit.id == unit.id, "Related unit should match"
    
    @settings(max_examples=100)
    @given(
        test=valid_test_strategy(),
        unit1=valid_unit_strategy(),
        unit2=valid_unit_strategy(),
        pop_tag1=valid_population_tag_strategy(),
        pop_tag2=valid_population_tag_strategy()
    )
    def test_property_18_multiple_reference_ranges_support(
        self, test, unit1, unit2, pop_tag1, pop_tag2
    ):
        """Property 18: Multiple reference ranges support
        
        Feature: lab-test-interpreter, Property 18: Multiple reference ranges support
        Validates: Requirements 10.5
        
        For any test with multiple reference ranges (different populations or sources), 
        the system should store all ranges and retrieve the appropriate one based on 
        the requested population tag.
        """
        # Ensure units have different IDs
        assume(unit1.id != unit2.id)
        # Ensure population tags are different
        assume(pop_tag1 != pop_tag2)
        
        with get_test_db_session() as db_session:
            # Add test and units to database
            db_session.add(test)
            db_session.add(unit1)
            db_session.add(unit2)
            db_session.commit()
            
            # Create multiple reference ranges for the same test
            ref_range1 = ReferenceRange(
                test_id=test.id,
                unit_id=unit1.id,
                min_value=Decimal('10.0'),
                max_value=Decimal('100.0'),
                population_tag=pop_tag1,
                source_reference="Source 1"
            )
            
            ref_range2 = ReferenceRange(
                test_id=test.id,
                unit_id=unit2.id,
                min_value=Decimal('20.0'),
                max_value=Decimal('200.0'),
                population_tag=pop_tag2,
                source_reference="Source 2"
            )
            
            db_session.add_all([ref_range1, ref_range2])
            db_session.commit()
            
            # Verify both ranges are stored
            all_ranges = db_session.query(ReferenceRange).filter(
                ReferenceRange.test_id == test.id
            ).all()
            
            assert len(all_ranges) >= 2, "Should store multiple reference ranges for the same test"
            
            # Retrieve specific range by population tag
            retrieved_range1 = db_session.query(ReferenceRange).filter(
                ReferenceRange.test_id == test.id,
                ReferenceRange.population_tag == pop_tag1
            ).first()
            
            retrieved_range2 = db_session.query(ReferenceRange).filter(
                ReferenceRange.test_id == test.id,
                ReferenceRange.population_tag == pop_tag2
            ).first()
            
            # Verify correct ranges are retrieved
            assert retrieved_range1 is not None, "Should retrieve range for population 1"
            assert retrieved_range1.population_tag == pop_tag1, "Should match requested population tag"
            assert retrieved_range1.unit_id == unit1.id, "Should have correct unit"
            
            assert retrieved_range2 is not None, "Should retrieve range for population 2"
            assert retrieved_range2.population_tag == pop_tag2, "Should match requested population tag"
            assert retrieved_range2.unit_id == unit2.id, "Should have correct unit"
            
            # Verify ranges are distinct
            assert retrieved_range1.id != retrieved_range2.id, "Ranges should be distinct"
    
    @settings(max_examples=100)
    @given(
        test=valid_test_strategy(),
        unit=valid_unit_strategy(),
        population_tag=valid_population_tag_strategy()
    )
    def test_property_7_reference_range_retrieval_accuracy(
        self, test, unit, population_tag
    ):
        """Property 7: Reference range retrieval accuracy
        
        Feature: lab-test-interpreter, Property 7: Reference range retrieval accuracy
        Validates: Requirements 3.1
        
        For any valid combination of test ID, unit ID, and population tag, 
        the system should retrieve a reference range that matches all three criteria.
        """
        with get_test_db_session() as db_session:
            # Add test and unit to database
            db_session.add(test)
            db_session.add(unit)
            db_session.commit()
            
            # Create reference range with specific test, unit, and population
            min_val = Decimal('15.5')
            max_val = Decimal('95.3')
            source = "ABIM Reference"
            
            ref_range = ReferenceRange(
                test_id=test.id,
                unit_id=unit.id,
                min_value=min_val,
                max_value=max_val,
                population_tag=population_tag,
                source_reference=source
            )
            
            db_session.add(ref_range)
            db_session.commit()
            
            # Retrieve using the exact combination of test_id, unit_id, and population_tag
            retrieved_range = db_session.query(ReferenceRange).filter(
                ReferenceRange.test_id == test.id,
                ReferenceRange.unit_id == unit.id,
                ReferenceRange.population_tag == population_tag
            ).first()
            
            # Verify the retrieved range matches all criteria
            assert retrieved_range is not None, "Should retrieve a reference range"
            assert retrieved_range.test_id == test.id, "Retrieved range should match test_id"
            assert retrieved_range.unit_id == unit.id, "Retrieved range should match unit_id"
            assert retrieved_range.population_tag == population_tag, "Retrieved range should match population_tag"
            
            # Verify the range values are correct
            assert retrieved_range.min_value == min_val, "Min value should match"
            assert retrieved_range.max_value == max_val, "Max value should match"
            assert retrieved_range.source_reference == source, "Source reference should match"
