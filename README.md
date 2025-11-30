# Lab Test Interpreter

An educational web application that provides information about medical laboratory test results. Users can select a medical test, enter their test value with appropriate units, and receive educational information about typical reference ranges.

**⚠️ DISCLAIMER: This application provides educational content only and is not a substitute for professional medical advice, diagnosis, or treatment.**

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start with Docker](#quick-start-with-docker)
- [Local Development Setup](#local-development-setup)
- [Database Setup and Data Loading](#database-setup-and-data-loading)
- [API Documentation](#api-documentation)
- [Environment Variables](#environment-variables)
- [Testing](#testing)
- [Architecture Overview](#architecture-overview)
- [License](#license)

## Features

- **Test Search**: Search for medical tests by name or common abbreviations
- **Popular Tests**: Quick access to frequently used laboratory tests
- **Unit Conversion**: Automatic conversion between different measurement units (mg/dL, mmol/L, g/dL, etc.)
- **Reference Ranges**: Educational reference ranges from authoritative sources (ABIM, ACCP)
- **Value Classification**: Color-coded indicators showing if values are below, within, or above typical ranges
- **Educational Content**: Detailed information about what tests measure and what results may indicate
- **Safety Features**: Prominent disclaimers and educational language that avoids diagnostic terminology

## Project Structure

```
.
├── backend/                    # FastAPI backend
│   ├── app/                   # Application code
│   │   ├── main.py           # FastAPI application and API endpoints
│   │   ├── models.py         # SQLAlchemy database models
│   │   ├── schemas.py        # Pydantic request/response models
│   │   ├── database.py       # Database connection and session management
│   │   ├── test_service.py   # Test search and retrieval logic
│   │   ├── evaluation_service.py  # Value evaluation and classification
│   │   ├── unit_conversion_service.py  # Unit conversion logic
│   │   └── validation.py     # Data validation utilities
│   ├── tests/                # Backend tests (unit and property-based)
│   ├── scripts/              # Utility scripts
│   │   ├── load_initial_data.py  # Data loading script
│   │   └── verify_schema.py      # Schema verification
│   ├── data/                 # CSV data files
│   │   ├── tests.csv         # Test definitions
│   │   ├── units.csv         # Unit definitions
│   │   ├── test_units.csv    # Test-unit associations
│   │   ├── reference_ranges.csv  # Reference ranges
│   │   ├── interpretation_texts.csv  # Educational content
│   │   └── test_aliases.csv  # Test name aliases
│   ├── alembic/              # Database migrations
│   ├── requirements.txt      # Python dependencies
│   └── Dockerfile           # Backend container definition
├── frontend/                 # React TypeScript frontend
│   ├── src/                 # Source code
│   │   ├── pages/          # Page components (HomePage, TestDetailPage)
│   │   ├── components/     # Reusable components (ResultDisplay, TestInfoTab)
│   │   ├── api/            # API client and React Query hooks
│   │   └── types/          # TypeScript type definitions
│   ├── package.json        # Node.js dependencies
│   └── Dockerfile          # Frontend container definition
└── docker-compose.yml       # Docker orchestration
```

## Prerequisites

### For Docker Deployment (Recommended)
- Docker 20.10+
- Docker Compose 2.0+

### For Local Development
- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL 15+ (or use Docker for database only)

## Quick Start with Docker

This is the fastest way to get the application running.

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lab-test-interpreter
   ```

2. **Copy environment files**
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```
   
   This will:
   - Start PostgreSQL database
   - Build and start the FastAPI backend
   - Build and start the React frontend
   - Run database migrations
   - Load initial data from CSV files

4. **Access the application**
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Documentation (Swagger UI)**: http://localhost:8000/docs
   - **Alternative API Documentation (ReDoc)**: http://localhost:8000/redoc

5. **Stop the services**
   ```bash
   docker-compose down
   ```
   
   To remove all data and start fresh:
   ```bash
   docker-compose down -v
   ```

## Local Development Setup

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   
   # On Linux/Mac:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and configure your database connection:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/labtest
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Load initial data**
   ```bash
   python scripts/load_initial_data.py
   ```

7. **Start the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   
   The API will be available at http://localhost:8000

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` to point to your backend:
   ```
   VITE_API_URL=http://localhost:8000/api
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```
   
   The frontend will be available at http://localhost:5173 (Vite default port)

## Database Setup and Data Loading

### Database Schema

The application uses PostgreSQL with the following main tables:
- `tests` - Medical test definitions
- `units` - Measurement units with conversion factors
- `test_units` - Many-to-many relationship between tests and valid units
- `reference_ranges` - Reference ranges for tests by population
- `interpretation_texts` - Educational content for low/normal/high values
- `test_aliases` - Alternative names and abbreviations for tests

For detailed schema information, see [backend/DATABASE.md](backend/DATABASE.md).

### Running Migrations

Migrations are managed with Alembic:

```bash
cd backend

# Run all pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history

# Create a new migration (after modifying models)
alembic revision --autogenerate -m "Description of changes"
```

### Loading Initial Data

The application includes a data loading script that populates the database from CSV files:

```bash
cd backend
python scripts/load_initial_data.py
```

**What it does:**
1. Validates all CSV files for required fields and data integrity
2. Checks interpretation texts for forbidden diagnostic/treatment language
3. Loads data in the correct order to satisfy foreign key constraints
4. Skips duplicate entries (idempotent - safe to run multiple times)

**Data Sources:**
- `data/tests.csv` - Test definitions with descriptions and clinical information
- `data/units.csv` - Measurement units with conversion factors to base units
- `data/test_units.csv` - Valid unit associations for each test
- `data/reference_ranges.csv` - Reference ranges from ABIM and ACCP sources
- `data/interpretation_texts.csv` - Educational content (reviewed for safety)
- `data/test_aliases.csv` - Common abbreviations (e.g., "FBG" for "Fasting Blood Glucose")

**Data Validation:**
The loading script performs comprehensive validation:
- Required fields must be present
- Numeric values must be valid
- Foreign key references must exist
- Interpretation texts are scanned for forbidden diagnostic language
- Conversion factors must be positive numbers

For more details on the data format and validation rules, see [backend/data/README.md](backend/data/README.md).

## API Documentation

The FastAPI backend provides automatic interactive API documentation.

### Accessing API Documentation

- **Swagger UI**: http://localhost:8000/docs
  - Interactive interface to test API endpoints
  - View request/response schemas
  - Try out API calls directly from the browser

- **ReDoc**: http://localhost:8000/redoc
  - Alternative documentation format
  - Better for reading and printing

### API Endpoints

#### GET /api/tests
Get list of all tests or filter by popular tests.

**Query Parameters:**
- `popular` (optional, boolean): If true, return only popular tests

**Response:** Array of TestSummary objects

**Example:**
```bash
curl http://localhost:8000/api/tests?popular=true
```

#### GET /api/tests/search
Search for tests by name or abbreviation.

**Query Parameters:**
- `q` (required, string): Search query

**Response:** Array of TestSummary objects matching the query

**Example:**
```bash
curl http://localhost:8000/api/tests/search?q=glucose
```

#### GET /api/tests/{test_id}
Get detailed information about a specific test.

**Path Parameters:**
- `test_id` (required, integer): Test ID

**Response:** TestDetail object with valid units and populations

**Example:**
```bash
curl http://localhost:8000/api/tests/1
```

#### POST /api/evaluate
Evaluate a test value against reference ranges.

**Request Body:**
```json
{
  "test_id": 1,
  "value": 95.5,
  "unit_id": 2,
  "population": "adult_general"
}
```

**Response:** EvaluationResult with classification, interpretation, and disclaimer

**Example:**
```bash
curl -X POST http://localhost:8000/api/evaluate \
  -H "Content-Type: application/json" \
  -d '{"test_id": 1, "value": 95.5, "unit_id": 2, "population": "adult_general"}'
```

### Response Models

All API responses use Pydantic models for validation. See the Swagger UI documentation for complete schema definitions, or refer to [backend/app/schemas.py](backend/app/schemas.py).

## Environment Variables

### Backend Environment Variables

Create a `.env` file in the `backend/` directory with the following variables:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://labuser:labpass@db:5432/labtest` | Yes |
| `CORS_ORIGINS` | Comma-separated list of allowed CORS origins | `http://localhost:3000` | Yes |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) | `INFO` | No |

**Example `.env` file:**
```env
DATABASE_URL=postgresql://labuser:labpass@localhost:5432/labtest
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
LOG_LEVEL=INFO
```

**Database URL Format:**
```
postgresql://[user]:[password]@[host]:[port]/[database]
```

### Frontend Environment Variables

Create a `.env` file in the `frontend/` directory with the following variables:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `VITE_API_URL` | Backend API base URL | `http://localhost:8000/api` | Yes |

**Example `.env` file:**
```env
VITE_API_URL=http://localhost:8000/api
```

**Note:** Vite requires environment variables to be prefixed with `VITE_` to be exposed to the client-side code.

## Testing

The application includes comprehensive test coverage with both unit tests and property-based tests.

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_evaluation_service.py

# Run property-based tests only
pytest tests/test_*_properties.py

# Run with verbose output
pytest -v
```

**Test Categories:**
- **Unit Tests**: Test specific functionality with concrete examples
- **Property-Based Tests**: Use Hypothesis to test properties across many random inputs
- **Integration Tests**: Test API endpoints end-to-end

**Key Test Files:**
- `tests/test_evaluation_service.py` - Value classification and interpretation
- `tests/test_unit_conversion_service.py` - Unit conversion logic
- `tests/test_test_service.py` - Search and retrieval
- `tests/test_api_endpoints.py` - API endpoint integration tests
- `tests/test_*_properties.py` - Property-based tests for correctness properties

### Frontend Tests

```bash
cd frontend

# Run all tests
npm test

# Run tests in watch mode
npm run test:watch

# Run with coverage
npm run test:coverage

# Run specific test file
npm test -- ResultDisplay.test.tsx
```

**Test Categories:**
- **Component Tests**: Test React components with React Testing Library
- **Property-Based Tests**: Use fast-check to test UI properties
- **API Client Tests**: Test API integration layer

**Key Test Files:**
- `src/components/ResultDisplay.test.tsx` - Result display component
- `src/components/TestInfoTab.test.tsx` - Test information display
- `src/pages/TestDetailPage.test.tsx` - Main calculator page
- `src/pages/HomePage.test.tsx` - Search and popular tests
- `src/api/client.test.ts` - API client functions

### Running All Tests

To run both backend and frontend tests:

```bash
# Backend tests
cd backend && pytest && cd ..

# Frontend tests
cd frontend && npm test -- --run && cd ..
```

## Architecture Overview

### Three-Tier Architecture

```
┌─────────────────────────────────────────┐
│         Client Layer (Browser)          │
│                                         │
│  React + TypeScript + Material UI      │
│  - Home Page (Search & Popular Tests)  │
│  - Test Detail Page (Calculator)       │
│  - Result Display & Test Info          │
└─────────────────┬───────────────────────┘
                  │ HTTPS/REST
                  │
┌─────────────────▼───────────────────────┐
│          API Layer (FastAPI)            │
│                                         │
│  - RESTful API Endpoints               │
│  - Request/Response Validation         │
│  - Business Logic Services:            │
│    • TestService (search & retrieval)  │
│    • EvaluationService (classification)│
│    • UnitConversionService (units)     │
└─────────────────┬───────────────────────┘
                  │ SQL (SQLAlchemy ORM)
                  │
┌─────────────────▼───────────────────────┐
│       Data Layer (PostgreSQL)           │
│                                         │
│  - Tests, Units, Reference Ranges      │
│  - Interpretation Texts                │
│  - Test Aliases for Search             │
└─────────────────────────────────────────┘
```

### Key Design Principles

1. **Separation of Concerns**: Clear boundaries between presentation, business logic, and data access
2. **Type Safety**: TypeScript on frontend, Pydantic models on backend
3. **Educational Focus**: Prominent disclaimers, no diagnostic language
4. **Data Integrity**: Comprehensive validation at data loading and API layers
5. **Testability**: Property-based tests verify correctness across many inputs

### Technology Stack

**Frontend:**
- React 18 with TypeScript
- Material UI (MUI) for components
- React Query for API state management
- React Hook Form + Yup for validation
- Vite for build tooling

**Backend:**
- FastAPI (Python 3.11+)
- SQLAlchemy 2.0 ORM
- Alembic for migrations
- Pydantic for validation
- Hypothesis for property-based testing

**Database:**
- PostgreSQL 15+

**Deployment:**
- Docker & Docker Compose
- Nginx for frontend serving

## License

This project is for educational purposes only.

**Medical Disclaimer:** This application provides educational information about laboratory test results and is not intended to diagnose, treat, cure, or prevent any disease. Always consult with a qualified healthcare provider for medical advice, diagnosis, and treatment.
