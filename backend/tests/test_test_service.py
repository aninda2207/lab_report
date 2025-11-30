"""Tests for TestService."""
import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Test, Unit, TestUnit, TestAlias, ReferenceRange
from app.test_service import TestService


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
def sample_data(db_session):
    """Create sample test data."""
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
    unit_g_dl = Unit(
        id=3,
        name="grams per deciliter",
        symbol="g/dL",
        conversion_factor_to_base=Decimal("1.0")
    )
    
    db_session.add_all([unit_mg_dl, unit_mmol_l, unit_g_dl])
    db_session.commit()
    
    # Create tests
    test_glucose = Test(
        id=1,
        name="Glucose",
        short_name="GLU",
        description="Blood glucose test",
        body_system="Endocrine",
        is_popular=True
    )
    test_hemoglobin = Test(
        id=2,
        name="Hemoglobin",
        short_name="Hb",
        description="Hemoglobin level test",
        body_system="Hematology",
        is_popular=True
    )
    test_creatinine = Test(
        id=3,
        name="Creatinine",
        short_name="Cr",
        description="Kidney function test",
        body_system="Renal",
        is_popular=False
    )
    
    db_session.add_all([test_glucose, test_hemoglobin, test_creatinine])
    db_session.commit()
    
    # Create test aliases
    alias_fbg = TestAlias(test_id=1, alias="FBG")
    alias_blood_sugar = TestAlias(test_id=1, alias="Blood Sugar")
    alias_hgb = TestAlias(test_id=2, alias="HGB")
    
    db_session.add_all([alias_fbg, alias_blood_sugar, alias_hgb])
    db_session.commit()
    
    # Create test-unit relationships
    test_unit_1 = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
    test_unit_2 = TestUnit(test_id=1, unit_id=2, is_base_unit=False)
    test_unit_3 = TestUnit(test_id=2, unit_id=3, is_base_unit=True)
    
    db_session.add_all([test_unit_1, test_unit_2, test_unit_3])
    db_session.commit()
    
    # Create reference ranges
    ref_range_1 = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=Decimal("70.0"),
        max_value=Decimal("100.0"),
        population_tag="adult_general",
        source_reference="ABIM"
    )
    
    db_session.add(ref_range_1)
    db_session.commit()
    
    return {
        "tests": {
            "glucose": test_glucose,
            "hemoglobin": test_hemoglobin,
            "creatinine": test_creatinine
        },
        "units": {
            "mg_dl": unit_mg_dl,
            "mmol_l": unit_mmol_l,
            "g_dl": unit_g_dl
        }
    }


class TestTestService:
    """Tests for TestService class."""
    
    def test_search_tests_by_name_exact(self, db_session, sample_data):
        """Test searching for tests by exact name match."""
        service = TestService(db_session)
        
        results = service.search_tests("Glucose")
        
        assert len(results) == 1
        assert results[0].name == "Glucose"
    
    def test_search_tests_by_name_partial(self, db_session, sample_data):
        """Test searching for tests by partial name match."""
        service = TestService(db_session)
        
        results = service.search_tests("glu")
        
        assert len(results) == 1
        assert results[0].name == "Glucose"
    
    def test_search_tests_case_insensitive(self, db_session, sample_data):
        """Test that search is case-insensitive."""
        service = TestService(db_session)
        
        results = service.search_tests("GLUCOSE")
        
        assert len(results) == 1
        assert results[0].name == "Glucose"
    
    def test_search_tests_by_alias(self, db_session, sample_data):
        """Test searching for tests by alias."""
        service = TestService(db_session)
        
        results = service.search_tests("FBG")
        
        assert len(results) == 1
        assert results[0].name == "Glucose"
    
    def test_search_tests_by_alias_partial(self, db_session, sample_data):
        """Test searching for tests by partial alias match."""
        service = TestService(db_session)
        
        results = service.search_tests("Blood")
        
        assert len(results) == 1
        assert results[0].name == "Glucose"
    
    def test_search_tests_no_duplicates(self, db_session, sample_data):
        """Test that search returns no duplicates when matching both name and alias."""
        service = TestService(db_session)
        
        # Search for "glu" which matches both "Glucose" name and might match alias
        results = service.search_tests("glu")
        
        # Should only return one result even if it matches multiple criteria
        test_ids = [test.id for test in results]
        assert len(test_ids) == len(set(test_ids))
    
    def test_search_tests_no_match(self, db_session, sample_data):
        """Test searching with no matches."""
        service = TestService(db_session)
        
        results = service.search_tests("NonExistentTest")
        
        assert len(results) == 0
    
    def test_search_tests_empty_query(self, db_session, sample_data):
        """Test searching with empty query."""
        service = TestService(db_session)
        
        results = service.search_tests("")
        
        assert len(results) == 0
    
    def test_search_tests_whitespace_query(self, db_session, sample_data):
        """Test searching with whitespace-only query."""
        service = TestService(db_session)
        
        results = service.search_tests("   ")
        
        assert len(results) == 0
    
    def test_get_test_by_id_exists(self, db_session, sample_data):
        """Test retrieving a test by ID."""
        service = TestService(db_session)
        
        test = service.get_test_by_id(1)
        
        assert test is not None
        assert test.name == "Glucose"
        assert test.id == 1
    
    def test_get_test_by_id_not_exists(self, db_session, sample_data):
        """Test retrieving a non-existent test."""
        service = TestService(db_session)
        
        test = service.get_test_by_id(999)
        
        assert test is None
    
    def test_get_test_by_id_with_related_data(self, db_session, sample_data):
        """Test that get_test_by_id loads related data."""
        service = TestService(db_session)
        
        test = service.get_test_by_id(1)
        
        assert test is not None
        # Check that relationships are loaded
        assert len(test.test_units) > 0
        assert len(test.aliases) > 0
        assert len(test.reference_ranges) > 0
    
    def test_get_valid_units(self, db_session, sample_data):
        """Test retrieving valid units for a test."""
        service = TestService(db_session)
        
        units = service.get_valid_units(1)
        
        assert len(units) == 2
        unit_symbols = [unit.symbol for unit in units]
        assert "mg/dL" in unit_symbols
        assert "mmol/L" in unit_symbols
    
    def test_get_valid_units_single_unit(self, db_session, sample_data):
        """Test retrieving valid units for a test with one unit."""
        service = TestService(db_session)
        
        units = service.get_valid_units(2)
        
        assert len(units) == 1
        assert units[0].symbol == "g/dL"
    
    def test_get_valid_units_no_units(self, db_session, sample_data):
        """Test retrieving valid units for a test with no units."""
        service = TestService(db_session)
        
        units = service.get_valid_units(3)
        
        assert len(units) == 0
    
    def test_get_valid_units_non_existent_test(self, db_session, sample_data):
        """Test retrieving valid units for non-existent test."""
        service = TestService(db_session)
        
        units = service.get_valid_units(999)
        
        assert len(units) == 0
    
    def test_get_popular_tests(self, db_session, sample_data):
        """Test retrieving popular tests."""
        service = TestService(db_session)
        
        popular = service.get_popular_tests()
        
        assert len(popular) == 2
        test_names = [test.name for test in popular]
        assert "Glucose" in test_names
        assert "Hemoglobin" in test_names
        assert "Creatinine" not in test_names
    
    def test_get_popular_tests_none_marked(self, db_session):
        """Test retrieving popular tests when none are marked."""
        service = TestService(db_session)
        
        # Create test without is_popular flag
        test = Test(
            id=10,
            name="Test",
            description="Test description",
            is_popular=False
        )
        db_session.add(test)
        db_session.commit()
        
        popular = service.get_popular_tests()
        
        assert len(popular) == 0
