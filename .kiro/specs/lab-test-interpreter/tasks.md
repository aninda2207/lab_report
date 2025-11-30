# Implementation Plan

- [x] 1. Set up project structure and development environment




  - Create backend directory with FastAPI project structure (app/, tests/, scripts/, data/)
  - Create frontend directory with React TypeScript project using Vite
  - Set up Docker Compose with PostgreSQL, backend, and frontend services
  - Configure environment variables for database connection and API URLs
  - Initialize Git repository with .gitignore for Python and Node
  - Install all required dependencies (FastAPI, SQLAlchemy, React, Material UI, etc.)
  - _Requirements: 8.1, 8.2, 8.3_

- [x] 2. Set up database schema and migrations





  - Create SQLAlchemy models for tests, units, test_units, reference_ranges, interpretation_texts, test_aliases tables
  - Configure Alembic for database migrations
  - Generate initial Alembic migration for all tables
  - Create database indexes for search optimization (test name, aliases)
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 3. Implement data loading and validation




  - [x] 3.1 Create data validation utilities


    - Write validation functions for test data (required fields: name, description)
    - Write validation functions for unit data (required fields: name, symbol, conversion_factor)
    - Write validation functions for reference range data (required fields: test_id, unit_id, min_value, max_value, population_tag)
    - Write validation functions for interpretation text data (required fields: test_id, category, summary)
    - _Requirements: 10.4_

  - [x] 3.2 Write property test for data validation






    - **Property 17: Data validation on load**
    - **Validates: Requirements 10.4**

  - [x] 3.3 Create CSV data files and loading script





    - Create tests.csv with sample tests (Glucose, Hemoglobin, Creatinine, etc.)
    - Create units.csv with common units (mg/dL, mmol/L, g/dL, g/L, etc.)
    - Create test_units.csv linking tests to their valid units
    - Create reference_ranges.csv with ranges from ABIM/ACCP sources
    - Create interpretation_texts.csv with educational content for low/normal/high categories
    - Create test_aliases.csv with common abbreviations (FBG, Hb, Cr, etc.)
    - Write load_initial_data.py script that validates and loads all CSV files
    - _Requirements: 10.1, 10.2, 10.3, 10.5_

  - [x] 3.4 Write unit tests for data loading






    - Test successful data loading with valid CSV files
    - Test validation rejection of incomplete data
    - Test handling of duplicate entries
    - _Requirements: 10.4_

- [x] 4. Implement unit conversion service




  - [x] 4.1 Create UnitConversionService class


    - Implement convert(value, from_unit, to_unit) method using conversion factors
    - Implement get_base_unit(test_id) method to retrieve base unit for a test
    - Handle edge cases (same unit conversion, missing conversion factors)
    - _Requirements: 2.5_

  - [x] 4.2 Write property test for unit conversion round-trip






    - **Property 5: Unit conversion consistency**
    - **Validates: Requirements 2.5**

  - [x] 4.3 Write property test for unit conversion correctness






    - **Property 6: Unit conversion correctness**
    - **Validates: Requirements 2.5**

  - [x] 4.4 Write unit tests for unit conversion






    - Test common conversions (mg/dL to mmol/L for glucose: factor 0.0555)
    - Test same-unit conversion returns original value
    - Test conversion with base unit
    - _Requirements: 2.5_

- [x] 5. Implement evaluation service




  - [x] 5.1 Create EvaluationService class


    - Implement classify_value(value, ref_range) method that returns "below", "within", or "above"
    - Implement get_interpretation(test_id, status) method to fetch appropriate interpretation text
    - Implement evaluate_value(test_id, value, unit_id, population) main method
    - Integrate with UnitConversionService for unit conversion
    - Add logic to determine severity (normal, mild, significant) based on distance from range
    - _Requirements: 3.1, 3.2, 4.1, 4.2, 4.3, 4.4, 5.5_

  - [x] 5.2 Write property test for value classification






    - **Property 8: Value classification correctness**
    - **Validates: Requirements 3.2**

  - [x] 5.3 Write property test for interpretation category matching






    - **Property 11: Interpretation category matching**
    - **Validates: Requirements 4.2, 4.3, 4.4**

  - [x] 5.4 Write property test for critical value warning











    - **Property 14: Critical value warning**
    - **Validates: Requirements 5.5**

  - [x] 5.5 Write unit tests for evaluation service






    - Test classification at exact boundaries (value = min, value = max)
    - Test classification below, within, and above range
    - Test interpretation text retrieval for each category
    - Test critical value warning for extreme values
    - _Requirements: 3.2, 4.2, 4.3, 4.4, 5.5_

- [x] 6. Implement test search service





  - [x] 6.1 Create TestService class


    - Implement search_tests(query) method with case-insensitive substring matching
    - Search across test names and aliases
    - Implement get_test_by_id(test_id) method with related data (units, ranges)
    - Implement get_valid_units(test_id) method
    - Implement get_popular_tests() method
    - _Requirements: 1.2, 1.3, 1.5, 2.2_

  - [x] 6.2 Write property test for search matching






    - **Property 1: Search returns matching tests**
    - **Validates: Requirements 1.2, 1.5**

  - [x] 6.3 Write property test for alias search equivalence






    - **Property 2: Test alias search equivalence**
    - **Validates: Requirements 1.5**

  - [x] 6.4 Write property test for valid units filtering






    - **Property 3: Valid units filtering**
    - **Validates: Requirements 2.2**

  - [x] 6.5 Write unit tests for test service





    - Test search with exact match, partial match, no match
    - Test search by alias returns correct test
    - Test get_valid_units returns only associated units
    - Test get_popular_tests returns tests with is_popular=true
    - _Requirements: 1.2, 1.3, 1.5, 2.2_

- [x] 7. Implement API endpoints





  - [x] 7.1 Create Pydantic models for request/response


    - Create TestSummary, TestDetail, UnitInfo models
    - Create EvaluationRequest model with validation (positive value, required fields)
    - Create EvaluationResult, ReferenceRangeInfo, InterpretationInfo models
    - Add disclaimer text constant
    - _Requirements: 2.3, 2.4, 5.1_

  - [x] 7.2 Write property test for non-numeric input rejection






    - **Property 4: Non-numeric input rejection**
    - **Validates: Requirements 2.3**

  - [x] 7.3 Implement GET /api/tests endpoint


    - Return list of all tests or filter by popular=true
    - Use TestService.get_popular_tests() or get all
    - Return TestSummary list
    - _Requirements: 1.3_

  - [x] 7.4 Implement GET /api/tests/search endpoint


    - Accept query parameter q
    - Use TestService.search_tests(q)
    - Return TestSummary list
    - Handle empty query (400 Bad Request)
    - _Requirements: 1.2_

  - [x] 7.5 Implement GET /api/tests/{test_id} endpoint


    - Use TestService.get_test_by_id(test_id)
    - Return TestDetail with valid units
    - Handle not found (404)
    - _Requirements: 2.2_

  - [x] 7.6 Implement POST /api/evaluate endpoint


    - Accept EvaluationRequest body
    - Use EvaluationService.evaluate_value()
    - Return EvaluationResult with disclaimer
    - Handle validation errors (400), not found (404)
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4, 5.1_

  - [x] 7.7 Write property test for disclaimer presence






    - **Property 12: Disclaimer presence**
    - **Validates: Requirements 5.1**

  - [x] 7.8 Write property test for result display completeness






    - **Property 9: Result display completeness**
    - **Validates: Requirements 3.3, 3.4, 3.5**

  - [x] 7.9 Write unit tests for API endpoints





    - Test GET /api/tests returns list
    - Test GET /api/tests/search with valid query
    - Test GET /api/tests/{id} returns test detail
    - Test POST /api/evaluate with valid data returns result
    - Test validation errors (missing fields, invalid values)
    - Test 404 errors (invalid test_id)
    - _Requirements: 1.2, 1.3, 2.2, 3.1, 3.2, 3.3_

- [x] 8. Implement content safety validation





  - [x] 8.1 Create language safety checker

    - Create list of forbidden diagnostic phrases ("you have", "diagnosed with")
    - Create list of forbidden treatment phrases ("take", "prescribe", "medication")
    - Write check_interpretation_text() function to scan for forbidden phrases
    - _Requirements: 5.2, 5.3, 5.4_

  - [x] 8.2 Write property test for educational language compliance






    - **Property 13: Educational language compliance**
    - **Validates: Requirements 5.2, 5.3, 5.4**

  - [x] 8.3 Write unit tests for language safety






    - Test detection of diagnostic language
    - Test detection of treatment suggestions
    - Test approval of appropriate educational language
    - _Requirements: 5.2, 5.3, 5.4_


  - [x] 8.4 Add language safety check to data loading script


    - Run check_interpretation_text() on all interpretation texts during loading
    - Reject data if forbidden language detected
    - _Requirements: 5.2, 5.3, 5.4_

- [x] 9. Checkpoint - Ensure backend tests pass




  - Run all backend tests (unit and property tests)
  - Ensure all tests pass, ask the user if questions arise

- [x] 10. Implement frontend API client and types





  - Create TypeScript interfaces matching backend Pydantic models (TestSummary, TestDetail, EvaluationRequest, EvaluationResult)
  - Create API client functions using Axios (getTests, searchTests, getTestById, evaluateTest)
  - Set up React Query hooks for each API call
  - Add error handling for network errors and API errors
  - Configure API base URL from environment variable
  - _Requirements: 8.1, 8.2_

- [x] 11. Implement HomePage component




  - [x] 11.1 Create HomePage with search and popular tests

    - Create search bar with text input and search button
    - Fetch and display popular tests using useQuery
    - Display tests as clickable cards with test name and body system
    - Handle search input and trigger search on button click or Enter key
    - Navigate to test detail page on test selection
    - _Requirements: 1.1, 1.3, 1.4_

  - [x] 11.2 Write unit tests for HomePage





    - Test search bar renders
    - Test popular tests display
    - Test navigation on test selection
    - Test search triggers API call
    - _Requirements: 1.1, 1.3, 1.4_

- [x] 12. Implement TestDetailPage component





  - [x] 12.1 Create test selection and input form


    - Create test dropdown (autocomplete) with search
    - Create value input field (number type)
    - Create unit dropdown populated based on selected test
    - Create "Check Range (Educational)" button
    - Implement form validation with React Hook Form and Yup
    - Display validation errors inline
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 12.2 Write property test for non-numeric input rejection (frontend)






    - **Property 4: Non-numeric input rejection (client-side)**
    - **Validates: Requirements 2.3**

  - [x] 12.3 Write unit tests for TestDetailPage form






    - Test form renders with all fields
    - Test unit dropdown updates when test changes
    - Test validation errors display
    - Test form submission calls API
    - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [x] 13. Implement ResultDisplay component





  - [x] 13.1 Create result display with color-coded status


    - Display user value and unit
    - Display reference range (min-max) with unit
    - Display population tag
    - Display color-coded status chip (green/orange/red based on status)
    - Display interpretation text (summary and detailed)
    - Display prominent disclaimer box with red border
    - _Requirements: 3.3, 3.4, 3.5, 4.1, 5.1_

  - [x] 13.2 Write property test for status indicator consistency






    - **Property 10: Status indicator consistency**
    - **Validates: Requirements 3.4**

  - [x] 13.3 Write unit tests for ResultDisplay






    - Test all result fields render correctly
    - Test color coding matches status (green for within, orange/red for out of range)
    - Test disclaimer is always present
    - Test interpretation text displays
    - _Requirements: 3.3, 3.4, 3.5, 4.1, 5.1_

- [x] 14. Implement TestInfoTab component




  - [x] 14.1 Create test information display


    - Create tabbed interface (Result / Test Info)
    - Display test description (what it measures)
    - Display clinical uses
    - Display factors affecting results
    - Display when to consult a doctor guidance
    - Display educational disclaimers
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [x] 14.2 Write property test for test information completeness






    - **Property 15: Test information completeness**
    - **Validates: Requirements 6.2, 6.3, 6.4, 6.5**

  - [x] 14.3 Write unit tests for TestInfoTab






    - Test all information sections render
    - Test disclaimers are present
    - Test tab switching works
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 15. Implement error handling and loading states





  - Add loading spinners for API calls (React Query isLoading)
  - Add error messages for API failures (React Query isError)
  - Add empty states (no search results, no popular tests)
  - Add user-friendly error messages for validation errors
  - Add retry logic for failed API calls
  - _Requirements: 9.1, 9.2, 9.3_

- [x] 16. Add database property tests





  - [x]* 16.1 Write property test for reference range associations


    - **Property 16: Reference range associations**
    - **Validates: Requirements 7.3, 7.4, 7.5**

  - [x]* 16.2 Write property test for multiple reference ranges support


    - **Property 18: Multiple reference ranges support**
    - **Validates: Requirements 10.5**

  - [x]* 16.3 Write property test for reference range retrieval accuracy


    - **Property 7: Reference range retrieval accuracy**
    - **Validates: Requirements 3.1**

- [x] 17. Checkpoint - Ensure all tests pass





  - Run all backend and frontend tests
  - Ensure all tests pass, ask the user if questions arise

- [x] 18. Add styling and polish





  - Apply Material UI theme with medical/professional color scheme
  - Ensure responsive design for mobile and desktop
  - Add proper spacing and typography
  - Style disclaimer box prominently (red border, warning icon)
  - Add loading animations
  - Ensure accessibility (ARIA labels, keyboard navigation)
  - _Requirements: 3.4, 5.1_

- [x] 19. Update documentation





  - Update README.md with complete setup instructions
  - Document API endpoints in FastAPI automatic docs (Swagger UI)
  - Document environment variables
  - Document data loading process
  - Add code comments for complex logic (unit conversion, classification)
  - _Requirements: 8.1, 8.2_

- [x] 20. Final checkpoint - Ensure all tests pass






  - Run full test suite (backend and frontend)
  - Verify Docker deployment works end-to-end
  - Ensure all tests pass, ask the user if questions arise
