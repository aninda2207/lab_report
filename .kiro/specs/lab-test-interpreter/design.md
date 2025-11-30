# Design Document

## Overview

The Lab Test Interpreter is a full-stack web application that provides educational information about medical laboratory test results. The system consists of a React TypeScript frontend, a FastAPI Python backend, and a PostgreSQL database. Users can search for medical tests, enter their values with appropriate units, and receive educational information comparing their values to reference ranges with clear disclaimers that the information is for educational purposes only.

The application emphasizes safety through prominent disclaimers, educational language that avoids diagnostic terminology, and clear guidance to consult healthcare professionals. The architecture separates concerns into distinct layers (presentation, API, business logic, data access) to ensure maintainability and extensibility.

## Architecture

### System Architecture

The application follows a three-tier architecture:

```
┌─────────────────────────────────────────┐
│         Client Layer (Browser)          │
│                                         │
│  React + TypeScript + Material UI      │
│  - Home Page (Search & Popular Tests)  │
│  - Test Detail Page (Calculator)       │
│  - Test Info Tab                       │
└─────────────────┬───────────────────────┘
                  │ HTTPS/REST
                  │
┌─────────────────▼───────────────────────┐
│          API Layer (FastAPI)            │
│                                         │
│  - Test Search & Retrieval             │
│  - Unit Conversion Logic               │
│  - Range Evaluation Logic              │
│  - Interpretation Selection            │
└─────────────────┬───────────────────────┘
                  │ SQL
                  │
┌─────────────────▼───────────────────────┐
│       Data Layer (PostgreSQL)           │
│                                         │
│  - Tests, Units, Test-Units            │
│  - Reference Ranges                    │
│  - Interpretation Texts                │
└─────────────────────────────────────────┘
```

### Technology Stack

**Frontend:**
- React 18+ with TypeScript for type safety
- Material UI (MUI) for consistent, accessible UI components
- React Hook Form + Yup for form validation
- React Query for API state management and caching
- React Router for navigation

**Backend:**
- FastAPI (Python 3.10+) for async REST API
- SQLAlchemy 2.0 as ORM
- Pydantic for request/response validation
- Alembic for database migrations

**Database:**
- PostgreSQL 15+ for relational data storage
- Full-text search capabilities for test search

**Deployment:**
- Docker containers for both frontend and backend
- Docker Compose for local development
- Environment-based configuration

## Components and Interfaces

### Frontend Components

#### 1. HomePage Component
- **Purpose**: Landing page with search and popular tests
- **Props**: None (fetches data via React Query)
- **State**: 
  - `searchQuery: string` - current search input
  - `popularTests: Test[]` - list of popular tests
- **Key Methods**:
  - `handleSearch(query: string)` - triggers test search
  - `handleTestSelect(testId: number)` - navigates to test detail

#### 2. TestDetailPage Component
- **Purpose**: Main calculator interface for test evaluation
- **Props**: `testId?: number` (from route params)
- **State**:
  - `selectedTest: Test | null`
  - `value: number | null`
  - `selectedUnit: Unit | null`
  - `evaluationResult: EvaluationResult | null`
- **Key Methods**:
  - `handleTestChange(testId: number)` - loads test and valid units
  - `handleEvaluate()` - submits evaluation request
  - `handleUnitChange(unitId: number)` - updates selected unit

#### 3. ResultDisplay Component
- **Purpose**: Shows evaluation results with color-coded status
- **Props**: `result: EvaluationResult`
- **Renders**:
  - User value and unit
  - Reference range with population tag
  - Color-coded status chip (green/orange/red)
  - Interpretation text
  - Prominent disclaimer

#### 4. TestInfoTab Component
- **Purpose**: Displays educational information about the test
- **Props**: `test: Test`
- **Renders**:
  - Test description and clinical uses
  - Factors affecting results
  - When to consult a doctor
  - Educational disclaimers

### Backend API Endpoints

#### GET /api/tests
- **Purpose**: List all available tests
- **Query Params**: 
  - `popular: bool` (optional) - filter to popular tests only
- **Response**: `List[TestSummary]`
- **Status Codes**: 200 OK

#### GET /api/tests/search
- **Purpose**: Search tests by name or abbreviation
- **Query Params**:
  - `q: string` (required) - search query
- **Response**: `List[TestSummary]`
- **Status Codes**: 200 OK, 400 Bad Request

#### GET /api/tests/{test_id}
- **Purpose**: Get detailed test information including valid units
- **Path Params**: `test_id: int`
- **Response**: `TestDetail`
- **Status Codes**: 200 OK, 404 Not Found

#### POST /api/evaluate
- **Purpose**: Evaluate a test value against reference ranges
- **Request Body**:
```json
{
  "test_id": 1,
  "value": 95.5,
  "unit_id": 2,
  "population": "adult_general"
}
```
- **Response**: `EvaluationResult`
- **Status Codes**: 200 OK, 400 Bad Request, 404 Not Found

### Service Layer Components

#### TestService
- **Purpose**: Business logic for test operations
- **Methods**:
  - `search_tests(query: str) -> List[Test]` - searches tests with fuzzy matching
  - `get_test_by_id(test_id: int) -> Test` - retrieves test with related data
  - `get_valid_units(test_id: int) -> List[Unit]` - gets units for a test

#### EvaluationService
- **Purpose**: Core evaluation logic
- **Methods**:
  - `evaluate_value(test_id, value, unit_id, population) -> EvaluationResult`
  - `convert_to_base_unit(value, unit) -> float` - unit conversion
  - `classify_value(value, ref_range) -> Status` - determines if low/normal/high
  - `get_interpretation(test_id, status) -> InterpretationText` - fetches educational text

#### UnitConversionService
- **Purpose**: Handles unit conversions
- **Methods**:
  - `convert(value: float, from_unit: Unit, to_unit: Unit) -> float`
  - `get_base_unit(test_id: int) -> Unit` - retrieves base unit for a test

## Data Models

### Database Schema

#### tests table
```sql
CREATE TABLE tests (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    short_name VARCHAR(50),
    description TEXT,
    body_system VARCHAR(100),
    notes_general TEXT,
    is_popular BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### units table
```sql
CREATE TABLE units (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    conversion_factor_to_base DECIMAL(20, 10) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### test_units table (junction table)
```sql
CREATE TABLE test_units (
    id SERIAL PRIMARY KEY,
    test_id INTEGER NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    unit_id INTEGER NOT NULL REFERENCES units(id) ON DELETE CASCADE,
    is_base_unit BOOLEAN DEFAULT FALSE,
    UNIQUE(test_id, unit_id)
);
```

#### reference_ranges table
```sql
CREATE TABLE reference_ranges (
    id SERIAL PRIMARY KEY,
    test_id INTEGER NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    unit_id INTEGER NOT NULL REFERENCES units(id) ON DELETE CASCADE,
    min_value DECIMAL(20, 6),
    max_value DECIMAL(20, 6),
    population_tag VARCHAR(100) NOT NULL,
    source_reference TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### interpretation_texts table
```sql
CREATE TABLE interpretation_texts (
    id SERIAL PRIMARY KEY,
    test_id INTEGER NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    category VARCHAR(20) NOT NULL CHECK (category IN ('low', 'normal', 'high')),
    summary TEXT NOT NULL,
    detailed_text TEXT,
    severity_flag VARCHAR(20) CHECK (severity_flag IN ('info', 'warn', 'critical_seek_help')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### test_aliases table (for search)
```sql
CREATE TABLE test_aliases (
    id SERIAL PRIMARY KEY,
    test_id INTEGER NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    alias VARCHAR(100) NOT NULL,
    UNIQUE(alias)
);
```

### API Models (Pydantic)

#### TestSummary
```python
class TestSummary(BaseModel):
    id: int
    name: str
    short_name: Optional[str]
    body_system: Optional[str]
    is_popular: bool
```

#### TestDetail
```python
class TestDetail(BaseModel):
    id: int
    name: str
    short_name: Optional[str]
    description: Optional[str]
    body_system: Optional[str]
    notes_general: Optional[str]
    valid_units: List[UnitInfo]
    common_populations: List[str]
```

#### UnitInfo
```python
class UnitInfo(BaseModel):
    id: int
    name: str
    symbol: str
    is_base_unit: bool
```

#### EvaluationRequest
```python
class EvaluationRequest(BaseModel):
    test_id: int
    value: float
    unit_id: int
    population: str = "adult_general"
    
    @validator('value')
    def value_must_be_positive(cls, v):
        if v < 0:
            raise ValueError('Value must be non-negative')
        return v
```

#### EvaluationResult
```python
class EvaluationResult(BaseModel):
    test_name: str
    user_value: float
    user_unit: str
    reference_range: ReferenceRangeInfo
    status: str  # "below", "within", "above"
    status_severity: str  # "normal", "mild", "significant"
    interpretation: InterpretationInfo
    disclaimer: str
```

#### ReferenceRangeInfo
```python
class ReferenceRangeInfo(BaseModel):
    min_value: Optional[float]
    max_value: Optional[float]
    unit: str
    population_tag: str
    source_reference: Optional[str]
```

#### InterpretationInfo
```python
class InterpretationInfo(BaseModel):
    summary: str
    detailed_text: Optional[str]
    severity_flag: Optional[str]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property Reflection

After analyzing all acceptance criteria, several properties were identified as redundant or combinable:
- Interpretation text display properties (4.2, 4.3, 4.4) combined into single property about category matching
- Result display properties (3.3, 3.4, 3.5) combined into comprehensive display validation
- Language safety properties (5.2, 5.3, 5.4) combined into educational language validation
- Test info display properties (6.2-6.5) combined into comprehensive info validation
- Data association properties (7.3-7.5) combined into relationship integrity validation

This reduces redundancy while maintaining comprehensive coverage of all functional requirements.

### Core Correctness Properties

**Property 1: Search returns matching tests**
*For any* search query and test database, all returned tests should have names or aliases that match the search query (case-insensitive substring match).
**Validates: Requirements 1.2, 1.5**

**Property 2: Test alias search equivalence**
*For any* test with multiple aliases, searching by any alias should return the same test.
**Validates: Requirements 1.5**

**Property 3: Valid units filtering**
*For any* selected test, the unit dropdown should contain only units that are associated with that test in the test_units table.
**Validates: Requirements 2.2**

**Property 4: Non-numeric input rejection**
*For any* string that cannot be parsed as a positive number, the value input validation should reject it and prevent submission.
**Validates: Requirements 2.3**

**Property 5: Unit conversion consistency**
*For any* value and pair of units with known conversion factors, converting from unit A to unit B and back to unit A should return the original value (within floating-point precision tolerance).
**Validates: Requirements 2.5**

**Property 6: Unit conversion correctness**
*For any* value, source unit, and target unit, the converted value should equal the original value multiplied by the conversion factor ratio.
**Validates: Requirements 2.5**

**Property 7: Reference range retrieval accuracy**
*For any* valid combination of test ID, unit ID, and population tag, the system should retrieve a reference range that matches all three criteria.
**Validates: Requirements 3.1**

**Property 8: Value classification correctness**
*For any* numeric value and reference range, the classification should be "below" if value < min, "within" if min ≤ value ≤ max, and "above" if value > max.
**Validates: Requirements 3.2**

**Property 9: Result display completeness**
*For any* evaluation result, the display should contain the user's value, unit, reference range (min/max), population tag, and status indicator.
**Validates: Requirements 3.3, 3.4, 3.5**

**Property 10: Status indicator consistency**
*For any* evaluation result, the color-coded status indicator should match the classification: green for "within", orange/red for "below" or "above".
**Validates: Requirements 3.4**

**Property 11: Interpretation category matching**
*For any* evaluation result, the interpretation text category should match the value classification (low interpretation for "below", normal for "within", high for "above").
**Validates: Requirements 4.2, 4.3, 4.4**

**Property 12: Disclaimer presence**
*For any* evaluation result displayed to the user, the response should include a disclaimer stating the information is educational only and not for diagnosis.
**Validates: Requirements 5.1**

**Property 13: Educational language compliance**
*For any* interpretation text in the database, it should not contain diagnostic language (e.g., "you have", "diagnosed with"), treatment suggestions (e.g., "take", "prescribe"), or specific medication names.
**Validates: Requirements 5.2, 5.3, 5.4**

**Property 14: Critical value warning**
*For any* value that is more than 50% outside the reference range (below min or above max), the result should include additional text advising consultation with a healthcare provider.
**Validates: Requirements 5.5**

**Property 15: Test information completeness**
*For any* test, the test information display should include description (what it measures), clinical uses, factors affecting results, and consultation guidance.
**Validates: Requirements 6.2, 6.3, 6.4, 6.5**

**Property 16: Reference range associations**
*For any* reference range retrieved from the database, it should have valid foreign key associations to a test, a unit, and include a non-empty population tag.
**Validates: Requirements 7.3, 7.4, 7.5**

**Property 17: Data validation on load**
*For any* data record being loaded into the database, if required fields (name for tests, symbol for units, min/max for ranges) are missing, the validation should reject the record.
**Validates: Requirements 10.4**

**Property 18: Multiple reference ranges support**
*For any* test with multiple reference ranges (different populations or sources), the system should store all ranges and retrieve the appropriate one based on the requested population tag.
**Validates: Requirements 10.5**

## Error Handling

### Input Validation Errors

**Frontend Validation:**
- Non-numeric values in value field → Display inline error: "Please enter a valid number"
- Missing test selection → Display error: "Please select a test"
- Missing unit selection → Display error: "Please select a unit"
- Negative values → Display error: "Value must be non-negative"

**Backend Validation:**
- Invalid test_id → 404 Not Found with message: "Test not found"
- Invalid unit_id → 400 Bad Request with message: "Invalid unit for this test"
- Invalid population tag → 400 Bad Request with message: "Invalid population tag"
- Malformed request body → 422 Unprocessable Entity with Pydantic validation details

### Data Retrieval Errors

**No Reference Range Found:**
- When no reference range exists for the requested test/unit/population combination
- Response: 404 Not Found
- Message: "Reference range not available for this test, unit, and population combination"
- Frontend: Display message asking user to try different unit or contact support

**No Interpretation Text Found:**
- When interpretation text is missing for a test/category
- Fallback: Use generic interpretation text
- Log warning for content team to add missing interpretation

### Database Errors

**Connection Failures:**
- Backend: Retry logic with exponential backoff (3 attempts)
- If all retries fail: Return 503 Service Unavailable
- Frontend: Display user-friendly message: "Service temporarily unavailable. Please try again."

**Query Timeouts:**
- Set query timeout to 5 seconds
- If timeout: Return 504 Gateway Timeout
- Log slow query for optimization

### Unit Conversion Errors

**Missing Conversion Factor:**
- Should not occur if database integrity is maintained
- If occurs: Log critical error and return 500 Internal Server Error
- Message: "Unit conversion data unavailable"

**Conversion Overflow:**
- If converted value exceeds float limits
- Return 400 Bad Request
- Message: "Value too large for conversion"

## Testing Strategy

The Lab Test Interpreter will employ a comprehensive testing strategy combining unit tests, property-based tests, and integration tests to ensure correctness, safety, and reliability.

### Property-Based Testing

Property-based testing will be used to verify universal properties that should hold across all inputs. We will use **Hypothesis** (Python) for backend property tests and **fast-check** (TypeScript) for frontend property tests.

**Configuration:**
- Minimum 100 iterations per property test
- Each property test must include a comment explicitly referencing the correctness property from this design document
- Tag format: `# Feature: lab-test-interpreter, Property {number}: {property_text}`

**Backend Property Tests (Hypothesis):**

1. **Unit Conversion Properties:**
   - Property 5: Round-trip conversion (convert A→B→A returns original)
   - Property 6: Conversion correctness (value × conversion_factor)
   - Generators: Random floats (0.01 to 10000), random unit pairs with conversion factors

2. **Classification Properties:**
   - Property 8: Value classification correctness (below/within/above logic)
   - Generators: Random values, random reference ranges with min/max

3. **Search Properties:**
   - Property 1: Search returns matching tests
   - Property 2: Alias search equivalence
   - Generators: Random test names, random aliases, random search queries

4. **Validation Properties:**
   - Property 4: Non-numeric input rejection
   - Property 17: Data validation on load
   - Generators: Random strings (including special chars), incomplete data records

5. **Data Integrity Properties:**
   - Property 16: Reference range associations
   - Property 18: Multiple reference ranges support
   - Generators: Random test/unit/population combinations

**Frontend Property Tests (fast-check):**

1. **Display Properties:**
   - Property 9: Result display completeness
   - Property 10: Status indicator consistency
   - Generators: Random evaluation results with all fields

2. **Validation Properties:**
   - Property 4: Non-numeric input rejection (client-side)
   - Generators: Random strings, special characters, edge cases

### Unit Testing

Unit tests will verify specific examples, edge cases, and integration points between components.

**Backend Unit Tests (pytest):**

1. **Service Layer Tests:**
   - TestService: search with exact matches, partial matches, no matches
   - EvaluationService: specific test cases (glucose 95 mg/dL, hemoglobin 12 g/dL)
   - UnitConversionService: common conversions (mg/dL ↔ mmol/L for glucose)

2. **API Endpoint Tests:**
   - GET /api/tests: returns list, handles empty database
   - GET /api/tests/search: returns results, handles no matches
   - POST /api/evaluate: successful evaluation, validation errors (400), not found (404)

3. **Edge Cases:**
   - Values exactly at range boundaries (min, max)
   - Empty search queries
   - Missing optional fields
   - Very large and very small values

**Frontend Unit Tests (Jest + React Testing Library):**

1. **Component Tests:**
   - HomePage: renders search bar, displays popular tests, handles search
   - TestDetailPage: renders form, handles test selection, submits evaluation
   - ResultDisplay: renders all result fields, shows correct color for status
   - TestInfoTab: renders test information, displays disclaimers

2. **Form Validation Tests:**
   - Value input: accepts valid numbers, rejects non-numeric
   - Required field validation: test, value, unit
   - Form submission: calls API with correct data

3. **Integration Tests:**
   - Full user flow: search → select test → enter value → see result
   - Navigation: home → test detail → back to home
   - Error handling: API errors display user-friendly messages

### Integration Testing

Integration tests will verify end-to-end functionality across the full stack.

**API Integration Tests:**
- Database setup with test data
- Full evaluation flow: POST /api/evaluate with valid data → verify correct result
- Search flow: GET /api/tests/search → verify results match database
- Error scenarios: invalid IDs, missing data → verify correct error responses

**End-to-End Tests (Optional for MVP):**
- Playwright or Cypress tests for critical user journeys
- Search and evaluate a test
- View test information
- Handle validation errors

### Test Data Strategy

**Test Fixtures:**
- Small set of representative tests (Glucose, Hemoglobin, Creatinine)
- Multiple units per test (mg/dL, mmol/L, g/dL, g/L)
- Multiple reference ranges per test (adult male, adult female, pediatric)
- Complete interpretation texts for all categories

**Property Test Generators:**
- Constrained random generation to valid input spaces
- Example: values between 0 and 1000, realistic conversion factors (0.001 to 1000)
- Test names: alphanumeric strings with spaces, 3-50 characters

### Safety Testing

Given the medical nature of the application, additional safety checks:

1. **Disclaimer Verification:**
   - Every result must include disclaimer (Property 12)
   - Automated check in CI/CD pipeline

2. **Language Safety:**
   - Scan all interpretation texts for forbidden phrases (Property 13)
   - Maintain blocklist: "you have", "diagnosed", "prescribe", "take medication"
   - Fail build if forbidden language detected

3. **Critical Value Warnings:**
   - Verify extreme values trigger additional warnings (Property 14)
   - Test with values 2x, 3x outside ranges

## Deployment and Operations

### Environment Configuration

**Environment Variables:**
```
# Backend
DATABASE_URL=postgresql://user:pass@host:5432/labtest
SECRET_KEY=<random-secret-key>
CORS_ORIGINS=http://localhost:3000,https://app.example.com
LOG_LEVEL=INFO

# Frontend
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_ENV=development
```

### Database Migrations

- Use Alembic for schema migrations
- Migration files stored in `backend/alembic/versions/`
- Run migrations on deployment: `alembic upgrade head`

### Docker Setup

**Backend Dockerfile:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile:**
```dockerfile
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**Docker Compose (Development):**
```yaml
version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: labtest
      POSTGRES_USER: labuser
      POSTGRES_PASSWORD: labpass
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql://labuser:labpass@db:5432/labtest
    ports:
      - "8000:8000"
    depends_on:
      - db
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
```

### Initial Data Loading

**Data Loading Script:**
- Script: `backend/scripts/load_initial_data.py`
- Sources: CSV files in `backend/data/` directory
  - `tests.csv` - test definitions
  - `units.csv` - unit definitions
  - `test_units.csv` - test-unit associations
  - `reference_ranges.csv` - reference ranges from ABIM/ACCP
  - `interpretation_texts.csv` - educational content
- Run on first deployment: `python scripts/load_initial_data.py`
- Validates all data before insertion (Property 17)

### Monitoring and Logging

**Logging:**
- Backend: Structured JSON logging with Python `logging` module
- Log levels: DEBUG (development), INFO (production)
- Log all API requests, errors, and slow queries

**Metrics to Monitor:**
- API response times (p50, p95, p99)
- Error rates by endpoint
- Database query performance
- Search query patterns (for optimization)

### Security Considerations

**API Security:**
- CORS: Restrict to known frontend origins
- Rate limiting: 100 requests per minute per IP (using slowapi)
- Input validation: Pydantic models validate all inputs
- SQL injection prevention: SQLAlchemy ORM (no raw SQL)

**Data Security:**
- No storage of personal health information (PHI)
- Users enter values transiently (not stored)
- Reference data is public medical information
- HTTPS required in production

**Content Security:**
- All interpretation texts reviewed before deployment
- Disclaimer text cannot be modified by users
- Forbidden language checks in CI/CD pipeline

## Future Enhancements

### Phase 2 Features

1. **Age and Sex-Specific Ranges:**
   - Add age_min, age_max, sex fields to reference_ranges table
   - UI: Additional dropdowns for age and sex
   - More granular reference range matching

2. **User Accounts (Optional):**
   - Save test history (with explicit consent)
   - Track trends over time
   - Export results as PDF

3. **Multi-Language Support:**
   - Internationalization (i18n) for UI
   - Translated interpretation texts
   - Language selector in header

4. **Advanced Search:**
   - Elasticsearch for fuzzy search
   - Search by body system or symptoms
   - Autocomplete suggestions

5. **Mobile App:**
   - React Native app
   - Same backend API
   - Offline mode with cached reference ranges

### Scalability Considerations

- **Caching:** Redis for frequently accessed reference ranges
- **CDN:** Static assets served via CDN
- **Database:** Read replicas for search queries
- **API:** Horizontal scaling with load balancer

## Success Metrics

**Functional Correctness:**
- All property-based tests pass with 100 iterations
- All unit tests pass
- Zero critical bugs in production

**User Experience:**
- Page load time < 2 seconds
- API response time < 1 second
- Search results returned < 500ms

**Safety:**
- 100% of results include disclaimer
- Zero instances of diagnostic language in production
- All critical values trigger warnings

**Content Quality:**
- Reference ranges from authoritative sources (ABIM, ACCP)
- All common tests have interpretation texts
- Source citations for all reference ranges
