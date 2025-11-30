from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os

# Import models to ensure they're registered with SQLAlchemy
from app import models
from app.database import get_db
from app.schemas import (
    TestSummary, TestDetail, EvaluationRequest, EvaluationResult,
    UnitInfo, ReferenceRangeInfo, InterpretationInfo
)
from app.test_service import TestService
from app.evaluation_service import EvaluationService
from app.models import TestUnit

app = FastAPI(
    title="Lab Test Interpreter API",
    description="""
    ## Educational API for Medical Laboratory Test Interpretation
    
    This API provides educational information about medical laboratory test results.
    Users can search for tests, retrieve reference ranges, and evaluate test values
    against typical ranges.
    
    **⚠️ IMPORTANT DISCLAIMER:**
    This API provides educational content only and is not intended for medical diagnosis
    or treatment. Always consult with a qualified healthcare provider for proper
    evaluation and personalized medical advice.
    
    ### Features
    
    - **Test Search**: Search for medical tests by name or common abbreviations
    - **Test Information**: Retrieve detailed test information including valid units
    - **Value Evaluation**: Compare test values against reference ranges
    - **Unit Conversion**: Automatic conversion between different measurement units
    - **Educational Content**: Interpretation texts explaining what test results may indicate
    
    ### Data Sources
    
    Reference ranges are sourced from:
    - ABIM (American Board of Internal Medicine) Laboratory Reference Ranges
    - ACCP (American College of Clinical Pharmacy) Guidelines
    
    ### API Usage
    
    1. Search for a test using `/api/tests/search?q=glucose`
    2. Get test details including valid units using `/api/tests/{test_id}`
    3. Evaluate a test value using `POST /api/evaluate` with test_id, value, unit_id, and population
    
    All responses include appropriate disclaimers and educational language.
    """,
    version="1.0.0",
    contact={
        "name": "Lab Test Interpreter",
        "url": "https://github.com/yourusername/lab-test-interpreter",
    },
    license_info={
        "name": "Educational Use Only",
    },
)

# CORS configuration
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Lab Test Interpreter API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/tests", response_model=List[TestSummary], tags=["Tests"])
def get_tests(
    popular: Optional[bool] = Query(None, description="Filter to popular tests only"),
    db: Session = Depends(get_db)
):
    """Get list of all tests or filter by popular tests.
    
    Returns a list of available medical tests. Use the `popular` parameter to filter
    to only tests marked as popular (shown on the landing page).
    
    Args:
        popular: If True, return only popular tests. If None/False, return all tests.
        db: Database session dependency
        
    Returns:
        List of TestSummary objects containing test ID, name, short name, body system,
        and popularity flag.
        
    Example:
        GET /api/tests?popular=true
    """
    test_service = TestService(db)
    
    if popular:
        tests = test_service.get_popular_tests()
    else:
        # Get all tests
        tests = db.query(models.Test).all()
    
    return tests


@app.get("/api/tests/search", response_model=List[TestSummary], tags=["Tests"])
def search_tests(
    q: str = Query(..., description="Search query for test name or abbreviation", min_length=1),
    db: Session = Depends(get_db)
):
    """Search for tests by name or abbreviation.
    
    Performs case-insensitive substring matching across test names and aliases.
    For example, searching for "glucose" will match "Fasting Blood Glucose" and
    searching for "FBG" will match tests with that alias.
    
    Args:
        q: Search query string (required, minimum 1 character)
        db: Database session dependency
        
    Returns:
        List of TestSummary objects matching the search query. Returns empty list
        if no matches found.
        
    Raises:
        HTTPException: 400 Bad Request if query is empty
        
    Example:
        GET /api/tests/search?q=glucose
    """
    if not q or not q.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query parameter 'q' cannot be empty"
        )
    
    test_service = TestService(db)
    tests = test_service.search_tests(q)
    
    return tests


@app.get("/api/tests/{test_id}", response_model=TestDetail, tags=["Tests"])
def get_test_by_id(
    test_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed test information including valid units.
    
    Retrieves comprehensive information about a specific test including:
    - Test name, description, and clinical information
    - List of valid measurement units for this test
    - Common population categories for reference ranges
    
    Args:
        test_id: ID of the test to retrieve (from search results or test list)
        db: Database session dependency
        
    Returns:
        TestDetail object with complete test information, valid units list,
        and available population categories.
        
    Raises:
        HTTPException: 404 Not Found if test doesn't exist
        
    Example:
        GET /api/tests/1
    """
    test_service = TestService(db)
    test = test_service.get_test_by_id(test_id)
    
    if test is None:
        raise HTTPException(
            status_code=404,
            detail=f"Test with ID {test_id} not found"
        )
    
    # Build valid_units list from test_units relationship
    valid_units = []
    for test_unit in test.test_units:
        valid_units.append(UnitInfo(
            id=test_unit.unit.id,
            name=test_unit.unit.name,
            symbol=test_unit.unit.symbol,
            is_base_unit=test_unit.is_base_unit
        ))
    
    # Get common populations from reference ranges
    common_populations = list(set(
        ref_range.population_tag 
        for ref_range in test.reference_ranges
    ))
    
    # Build TestDetail response
    test_detail = TestDetail(
        id=test.id,
        name=test.name,
        short_name=test.short_name,
        description=test.description,
        body_system=test.body_system,
        notes_general=test.notes_general,
        valid_units=valid_units,
        common_populations=common_populations
    )
    
    return test_detail


@app.post("/api/evaluate", response_model=EvaluationResult, tags=["Evaluation"])
def evaluate_test_value(
    request: EvaluationRequest,
    db: Session = Depends(get_db)
):
    """Evaluate a test value against reference ranges.
    
    This is the main evaluation endpoint that:
    1. Retrieves the appropriate reference range for the test and population
    2. Converts the value to the reference range unit if needed
    3. Classifies the value as below, within, or above the range
    4. Determines severity (normal, mild, significant)
    5. Fetches educational interpretation text
    6. Includes prominent disclaimer
    
    **Educational Purpose Only**: Results are for educational purposes and should
    not be used for medical diagnosis or treatment decisions.
    
    Args:
        request: EvaluationRequest containing:
            - test_id: ID of the test (from /api/tests)
            - value: Numeric test result value (must be non-negative)
            - unit_id: ID of the measurement unit (from test's valid_units)
            - population: Population category (e.g., "adult_general", "adult_male")
        db: Database session dependency
        
    Returns:
        EvaluationResult containing:
        - User's value and unit
        - Reference range with min/max values and population
        - Status classification (below/within/above)
        - Severity level (normal/mild/significant)
        - Educational interpretation text
        - Prominent disclaimer
        
    Raises:
        HTTPException: 400 Bad Request for validation errors (negative values, invalid data)
        HTTPException: 404 Not Found if test, unit, or reference range not found
        
    Example Request:
        ```json
        {
          "test_id": 1,
          "value": 95.5,
          "unit_id": 2,
          "population": "adult_general"
        }
        ```
    """
    evaluation_service = EvaluationService(db)
    
    try:
        result = evaluation_service.evaluate_value(
            test_id=request.test_id,
            value=request.value,
            unit_id=request.unit_id,
            population=request.population
        )
        
        # Convert dict result to EvaluationResult model
        evaluation_result = EvaluationResult(
            test_name=result["test_name"],
            user_value=result["user_value"],
            user_unit=result["user_unit"],
            reference_range=ReferenceRangeInfo(**result["reference_range"]),
            status=result["status"],
            status_severity=result["status_severity"],
            interpretation=InterpretationInfo(**result["interpretation"]),
            disclaimer=result["disclaimer"]
        )
        
        return evaluation_result
        
    except ValueError as e:
        # Handle not found errors
        error_msg = str(e)
        if "not found" in error_msg.lower():
            raise HTTPException(status_code=404, detail=error_msg)
        else:
            raise HTTPException(status_code=400, detail=error_msg)
