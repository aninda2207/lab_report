# Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- Git installed
- (Optional) Node.js 18+ for local frontend development
- (Optional) Python 3.11+ for local backend development

## Getting Started

### 1. Clone and Setup

```bash
# If not already done, the repository is initialized
git status

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 2. Start with Docker (Recommended)

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 3. Access the Application

Once all services are running:

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs (Swagger UI)
- **Database:** localhost:5432 (user: labuser, password: labpass, db: labtest)

### 4. Verify Services

Check that all services are healthy:

```bash
# Check service status
docker-compose ps

# Test backend health
curl http://localhost:8000/health

# Test backend root
curl http://localhost:8000/
```

Expected responses:
- Health endpoint: `{"status": "healthy"}`
- Root endpoint: `{"message": "Lab Test Interpreter API", "status": "running"}`

## Local Development (Without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Note: For local development, you'll need to run PostgreSQL separately or update the DATABASE_URL in backend/.env to point to your local database.

## Running Tests

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Project Structure

```
.
├── backend/              # FastAPI backend
│   ├── app/             # Application code
│   │   ├── __init__.py
│   │   └── main.py      # FastAPI app entry point
│   ├── tests/           # Backend tests
│   ├── scripts/         # Utility scripts
│   ├── data/            # CSV data files
│   ├── requirements.txt # Python dependencies
│   ├── Dockerfile       # Backend container
│   └── .env.example     # Environment template
├── frontend/            # React TypeScript frontend
│   ├── src/            # Source code
│   │   ├── App.tsx     # Root component
│   │   ├── main.tsx    # Entry point
│   │   └── test/       # Test setup
│   ├── package.json    # Node dependencies
│   ├── vite.config.ts  # Vite configuration
│   ├── Dockerfile      # Frontend container
│   └── .env.example    # Environment template
├── docker-compose.yml   # Multi-container orchestration
├── .gitignore          # Git ignore rules
└── README.md           # Project documentation
```

## Troubleshooting

### Port Already in Use

If you get port conflicts:

```bash
# Change ports in docker-compose.yml
# For example, change "3000:80" to "3001:80" for frontend
```

### Database Connection Issues

```bash
# Check if database is healthy
docker-compose ps

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### Frontend Build Issues

```bash
# Clear node_modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Backend Issues

```bash
# View backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

## Next Steps

After verifying the setup works:

1. Proceed to Task 2: Set up database schema and migrations
2. Review the design document at `.kiro/specs/lab-test-interpreter/design.md`
3. Review the requirements at `.kiro/specs/lab-test-interpreter/requirements.md`
4. Follow the implementation plan in `.kiro/specs/lab-test-interpreter/tasks.md`

## Support

For issues or questions, refer to:
- Design Document: `.kiro/specs/lab-test-interpreter/design.md`
- Requirements: `.kiro/specs/lab-test-interpreter/requirements.md`
- Tasks: `.kiro/specs/lab-test-interpreter/tasks.md`
