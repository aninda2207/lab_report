"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import Test, Unit, TestUnit, ReferenceRange, InterpretationText


# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def test_db():
    """Create test database and tables."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Add test data
    # Create units
    unit_mg_dl = Unit(id=1, name="milligrams per deciliter", symbol="mg/dL", conversion_factor_to_base=1.0)
    unit_mmol_l = Unit(id=2, name="millimoles per liter", symbol="mmol/L", conversion_factor_to_base=0.0555)
    db.add(unit_mg_dl)
    db.add(unit_mmol_l)
    db.commit()
    
    # Create test
    test = Test(
        id=1,
        name="Glucose",
        short_name="GLU",
        description="Blood glucose test",
        body_system="Endocrine",
        is_popular=True
    )
    db.add(test)
    db.commit()
    
    # Create test-unit associations
    test_unit1 = TestUnit(test_id=1, unit_id=1, is_base_unit=True)
    test_unit2 = TestUnit(test_id=1, unit_id=2, is_base_unit=False)
    db.add(test_unit1)
    db.add(test_unit2)
    db.commit()
    
    # Create reference range
    ref_range = ReferenceRange(
        test_id=1,
        unit_id=1,
        min_value=70.0,
        max_value=100.0,
        population_tag="adult_general",
        source_reference="ABIM"
    )
    db.add(ref_range)
    db.commit()
    
    # Create interpretation texts
    interp_low = InterpretationText(
        test_id=1,
        category="low",
        summary="Below typical range",
        detailed_text="Low glucose levels may indicate hypoglycemia."
    )
    interp_normal = InterpretationText(
        test_id=1,
        category="normal",
        summary="Within typical range",
        detailed_text="Glucose levels are within the normal range."
    )
    interp_high = InterpretationText(
        test_id=1,
        category="high",
        summary="Above typical range",
        detailed_text="High glucose levels may indicate hyperglycemia."
    )
    db.add(interp_low)
    db.add(interp_normal)
    db.add(interp_high)
    db.commit()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_get_tests(test_db):
    """Test GET /api/tests endpoint."""
    client = TestClient(app)
    response = client.get("/api/tests")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["name"] == "Glucose"
    assert data[0]["is_popular"] is True


def test_get_popular_tests(test_db):
    """Test GET /api/tests with popular filter."""
    client = TestClient(app)
    response = client.get("/api/tests?popular=true")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["is_popular"] is True


def test_search_tests(test_db):
    """Test GET /api/tests/search endpoint."""
    client = TestClient(app)
    response = client.get("/api/tests/search?q=glucose")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["name"] == "Glucose"


def test_search_tests_empty_query(test_db):
    """Test GET /api/tests/search with empty query."""
    client = TestClient(app)
    response = client.get("/api/tests/search?q=")
    
    # FastAPI returns 422 for validation errors (min_length constraint)
    assert response.status_code == 422
    assert "detail" in response.json()


def test_get_test_by_id(test_db):
    """Test GET /api/tests/{test_id} endpoint."""
    client = TestClient(app)
    response = client.get("/api/tests/1")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Glucose"
    assert len(data["valid_units"]) == 2
    assert "adult_general" in data["common_populations"]


def test_get_test_by_id_not_found(test_db):
    """Test GET /api/tests/{test_id} with invalid ID."""
    client = TestClient(app)
    response = client.get("/api/tests/999")
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_evaluate_test_value(test_db):
    """Test POST /api/evaluate endpoint."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": 85.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert data["test_name"] == "Glucose"
    assert data["user_value"] == 85.0
    assert data["status"] == "within"
    assert data["status_severity"] == "normal"
    assert "educational purposes only" in data["disclaimer"]


def test_evaluate_test_value_below_range(test_db):
    """Test POST /api/evaluate with value below range."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": 50.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "below"
    assert data["interpretation"]["summary"] == "Below typical range"


def test_evaluate_test_value_above_range(test_db):
    """Test POST /api/evaluate with value above range."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": 150.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "above"
    assert data["interpretation"]["summary"] == "Above typical range"


def test_evaluate_negative_value(test_db):
    """Test POST /api/evaluate with negative value."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": -10.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 422  # Pydantic validation error
    assert "non-negative" in response.json()["detail"][0]["msg"]


def test_evaluate_invalid_test_id(test_db):
    """Test POST /api/evaluate with invalid test ID."""
    client = TestClient(app)
    request_data = {
        "test_id": 999,
        "value": 85.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_evaluate_missing_test_id(test_db):
    """Test POST /api/evaluate with missing test_id field."""
    client = TestClient(app)
    request_data = {
        "value": 85.0,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 422  # Pydantic validation error
    assert "test_id" in str(response.json()["detail"])


def test_evaluate_missing_value(test_db):
    """Test POST /api/evaluate with missing value field."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 422  # Pydantic validation error
    assert "value" in str(response.json()["detail"])


def test_evaluate_missing_unit_id(test_db):
    """Test POST /api/evaluate with missing unit_id field."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": 85.0,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 422  # Pydantic validation error
    assert "unit_id" in str(response.json()["detail"])


def test_evaluate_invalid_value_type(test_db):
    """Test POST /api/evaluate with non-numeric value."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": "not_a_number",
        "unit_id": 1,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 422  # Pydantic validation error


def test_evaluate_invalid_unit_id(test_db):
    """Test POST /api/evaluate with invalid unit_id."""
    client = TestClient(app)
    request_data = {
        "test_id": 1,
        "value": 85.0,
        "unit_id": 999,
        "population": "adult_general"
    }
    response = client.post("/api/evaluate", json=request_data)
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_search_tests_no_results(test_db):
    """Test GET /api/tests/search with query that returns no results."""
    client = TestClient(app)
    response = client.get("/api/tests/search?q=nonexistent")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0


def test_get_tests_empty_database():
    """Test GET /api/tests with empty database."""
    # Create a fresh database without test data
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    client = TestClient(app)
    response = client.get("/api/tests")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0
    
    db.close()
    Base.metadata.drop_all(bind=engine)
