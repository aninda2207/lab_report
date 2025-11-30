# Lab Test Interpreter - API Documentation

This document provides comprehensive documentation for the Lab Test Interpreter REST API.

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-domain.com`

## Interactive Documentation

The API provides automatic interactive documentation powered by FastAPI:

- **Swagger UI**: `http://localhost:8000/docs`
  - Interactive interface to test endpoints
  - View request/response schemas
  - Execute API calls directly from browser
  
- **ReDoc**: `http://localhost:8000/redoc`
  - Alternative documentation format
  - Better for reading and printing
  - Clean, organized layout

## Authentication

Currently, the API does not require authentication. All endpoints are publicly accessible.

## Response Format

All API responses use JSON format with appropriate HTTP status codes.

### Success Responses
- `200 OK` - Request successful
- `201 Created` - Resource created successfully

### Error Responses
- `400 Bad Request` - Invalid request data or validation error
- `404 Not Found` - Requested resource not found
- `422 Unprocessable Entity` - Request validation failed (Pydantic)
- `500 Internal Server Error` - Server error

### Error Response Format
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Endpoints

### Health Check

#### GET /health
Check if the API is running.

**Response:**
```json
{
  "status": "healthy"
}
```

---

### Test Management

#### GET /api/tests

Get list of all available tests or filter by popular tests.

**Query Parameters:**
- `popular` (optional, boolean): If `true`, return only popular tests

**Example Request:**
```bash
curl http://localhost:8000/api/tests?popular=true
```

**Example Response:**
```json
[
  {
    "id": 1,
    "name": "Fasting Blood Glucose",
    "short_name": "FBG",
    "body_system": "Endocrine",
    "is_popular": true
  },
  {
    "id": 2,
    "name": "Hemoglobin",
    "short_name": "Hb",
    "body_system": "Hematology",
    "is_popular": true
  }
]
```

**Status Codes:**
- `200 OK` - Success

---

#### GET /api/tests/search

Search for tests by name or abbreviation.

**Query Parameters:**
- `q` (required, string): Search query (minimum 1 character)

**Search Behavior:**
- Case-insensitive substring matching
- Searches both test names and aliases
- Returns all matching tests

**Example Request:**
```bash
curl "http://localhost:8000/api/tests/search?q=glucose"
```

**Example Response:**
```json
[
  {
    "id": 1,
    "name": "Fasting Blood Glucose",
    "short_name": "FBG",
    "body_system": "Endocrine",
    "is_popular": true
  },
  {
    "id": 5,
    "name": "Random Blood Glucose",
    "short_name": "RBG",
    "body_system": "Endocrine",
    "is_popular": false
  }
]
```

**Status Codes:**
- `200 OK` - Success (returns empty array if no matches)
- `400 Bad Request` - Query parameter missing or empty

---

#### GET /api/tests/{test_id}

Get detailed information about a specific test.

**Path Parameters:**
- `test_id` (required, integer): Test ID

**Example Request:**
```bash
curl http://localhost:8000/api/tests/1
```

**Example Response:**
```json
{
  "id": 1,
  "name": "Fasting Blood Glucose",
  "short_name": "FBG",
  "description": "Measures blood sugar levels after fasting for at least 8 hours",
  "body_system": "Endocrine",
  "notes_general": "Used to screen for and diagnose diabetes",
  "valid_units": [
    {
      "id": 1,
      "name": "milligrams per deciliter",
      "symbol": "mg/dL",
      "is_base_unit": true
    },
    {
      "id": 2,
      "name": "millimoles per liter",
      "symbol": "mmol/L",
      "is_base_unit": false
    }
  ],
  "common_populations": [
    "adult_general",
    "adult_male",
    "adult_female"
  ]
}
```

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - Test ID doesn't exist

---

### Value Evaluation

#### POST /api/evaluate

Evaluate a test value against reference ranges.

**Request Body:**
```json
{
  "test_id": 1,
  "value": 95.5,
  "unit_id": 1,
  "population": "adult_general"
}
```

**Request Body Schema:**
- `test_id` (required, integer): ID of the test
- `value` (required, number): Test result value (must be non-negative)
- `unit_id` (required, integer): ID of the measurement unit
- `population` (optional, string): Population category (default: "adult_general")

**Example Request:**
```bash
curl -X POST http://localhost:8000/api/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "test_id": 1,
    "value": 95.5,
    "unit_id": 1,
    "population": "adult_general"
  }'
```

**Example Response:**
```json
{
  "test_name": "Fasting Blood Glucose",
  "user_value": 95.5,
  "user_unit": "mg/dL",
  "reference_range": {
    "min_value": 70.0,
    "max_value": 100.0,
    "unit": "mg/dL",
    "population_tag": "adult_general",
    "source_reference": "ABIM Laboratory Reference Ranges"
  },
  "status": "within",
  "status_severity": "normal",
  "interpretation": {
    "summary": "Your fasting blood glucose is within the typical reference range for adults.",
    "detailed_text": "Fasting blood glucose measures the amount of sugar in your blood after not eating for at least 8 hours. Values within this range are considered normal and indicate proper glucose metabolism.",
    "severity_flag": "info"
  },
  "disclaimer": "This information is for educational purposes only and is not intended for medical diagnosis or treatment. Always consult with a qualified healthcare provider for proper evaluation and personalized medical advice."
}
```

**Status Classification:**
- `below` - Value is below the reference range minimum
- `within` - Value is within the reference range
- `above` - Value is above the reference range maximum

**Severity Levels:**
- `normal` - Value is within range
- `mild` - Value is slightly outside range (< 50% deviation)
- `significant` - Value is significantly outside range (> 50% deviation)

**Status Codes:**
- `200 OK` - Success
- `400 Bad Request` - Invalid request data (negative value, invalid unit for test)
- `404 Not Found` - Test, unit, or reference range not found

**Validation Rules:**
- Value must be non-negative
- Unit must be valid for the selected test
- Population must have a reference range defined

---

## Data Models

### TestSummary

Basic test information for lists and search results.

```typescript
{
  id: number;
  name: string;
  short_name: string | null;
  body_system: string | null;
  is_popular: boolean;
}
```

### TestDetail

Comprehensive test information including valid units.

```typescript
{
  id: number;
  name: string;
  short_name: string | null;
  description: string | null;
  body_system: string | null;
  notes_general: string | null;
  valid_units: UnitInfo[];
  common_populations: string[];
}
```

### UnitInfo

Measurement unit information.

```typescript
{
  id: number;
  name: string;
  symbol: string;
  is_base_unit: boolean;
}
```

### EvaluationRequest

Request body for value evaluation.

```typescript
{
  test_id: number;
  value: number;  // Must be non-negative
  unit_id: number;
  population?: string;  // Default: "adult_general"
}
```

### EvaluationResult

Complete evaluation result with interpretation.

```typescript
{
  test_name: string;
  user_value: number;
  user_unit: string;
  reference_range: ReferenceRangeInfo;
  status: "below" | "within" | "above";
  status_severity: "normal" | "mild" | "significant";
  interpretation: InterpretationInfo;
  disclaimer: string;
}
```

### ReferenceRangeInfo

Reference range details.

```typescript
{
  min_value: number | null;
  max_value: number | null;
  unit: string;
  population_tag: string;
  source_reference: string | null;
}
```

### InterpretationInfo

Educational interpretation text.

```typescript
{
  summary: string;
  detailed_text: string | null;
  severity_flag: "info" | "warn" | "critical_seek_help" | null;
}
```

---

## Common Use Cases

### 1. Search and Evaluate a Test

```bash
# Step 1: Search for a test
curl "http://localhost:8000/api/tests/search?q=glucose"

# Step 2: Get test details (use ID from search results)
curl http://localhost:8000/api/tests/1

# Step 3: Evaluate a value (use test_id and unit_id from details)
curl -X POST http://localhost:8000/api/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "test_id": 1,
    "value": 110,
    "unit_id": 1,
    "population": "adult_general"
  }'
```

### 2. Display Popular Tests on Landing Page

```bash
# Get popular tests
curl http://localhost:8000/api/tests?popular=true
```

### 3. Get All Available Tests

```bash
# Get all tests
curl http://localhost:8000/api/tests
```

---

## Rate Limiting

Currently, there is no rate limiting implemented. In production, consider implementing rate limiting to prevent abuse.

## CORS Configuration

The API supports Cross-Origin Resource Sharing (CORS). Allowed origins are configured via the `CORS_ORIGINS` environment variable.

**Development**: `http://localhost:3000,http://localhost:5173`
**Production**: Configure to match your frontend domain

---

## Error Handling

### Validation Errors (400 Bad Request)

```json
{
  "detail": "Search query parameter 'q' cannot be empty"
}
```

### Not Found Errors (404 Not Found)

```json
{
  "detail": "Test with ID 999 not found"
}
```

### Pydantic Validation Errors (422 Unprocessable Entity)

```json
{
  "detail": [
    {
      "loc": ["body", "value"],
      "msg": "Value must be non-negative",
      "type": "value_error"
    }
  ]
}
```

---

## Best Practices

### Client Implementation

1. **Always handle errors**: Check HTTP status codes and display user-friendly messages
2. **Cache test lists**: Popular tests and test details change infrequently
3. **Validate input**: Validate on client-side before sending to API
4. **Display disclaimers**: Always show the disclaimer from evaluation results
5. **Use appropriate units**: Only send unit_id values from the test's valid_units list

### Performance

1. **Use search endpoint**: More efficient than fetching all tests and filtering client-side
2. **Batch requests**: If you need multiple test details, consider implementing a batch endpoint
3. **Cache responses**: Use HTTP caching headers for test data

---

## Support and Resources

- **Interactive Docs**: http://localhost:8000/docs
- **GitHub Issues**: Report bugs and request features
- **Email**: support@example.com

---

## Changelog

### Version 1.0.0 (Current)
- Initial API release
- Test search and retrieval
- Value evaluation with reference ranges
- Unit conversion support
- Educational interpretation texts
