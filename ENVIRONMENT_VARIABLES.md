# Environment Variables Reference

This document provides a comprehensive reference for all environment variables used in the Lab Test Interpreter application.

## Backend Environment Variables

The backend uses environment variables for configuration. Create a `.env` file in the `backend/` directory.

### Required Variables

#### DATABASE_URL
- **Description**: PostgreSQL database connection string
- **Format**: `postgresql://[user]:[password]@[host]:[port]/[database]`
- **Example**: `postgresql://labuser:labpass@localhost:5432/labtest`
- **Docker Example**: `postgresql://labuser:labpass@db:5432/labtest`
- **Required**: Yes

#### CORS_ORIGINS
- **Description**: Comma-separated list of allowed CORS origins for API access
- **Format**: Comma-separated URLs (no spaces)
- **Example**: `http://localhost:3000,http://localhost:5173`
- **Default**: `http://localhost:3000`
- **Required**: Yes

### Optional Variables

#### LOG_LEVEL
- **Description**: Logging verbosity level
- **Valid Values**: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Default**: `INFO`
- **Example**: `LOG_LEVEL=DEBUG`
- **Required**: No

## Frontend Environment Variables

The frontend uses Vite, which requires environment variables to be prefixed with `VITE_`. Create a `.env` file in the `frontend/` directory.

### Required Variables

#### VITE_API_URL
- **Description**: Base URL for the backend API
- **Format**: Full URL including protocol and path
- **Example**: `http://localhost:8000/api`
- **Production Example**: `https://api.example.com/api`
- **Required**: Yes
- **Note**: Must be prefixed with `VITE_` to be accessible in client-side code

## Example Configuration Files

### Backend `.env` (Development)
```env
DATABASE_URL=postgresql://labuser:labpass@localhost:5432/labtest
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
LOG_LEVEL=DEBUG
```

### Backend `.env` (Docker)
```env
DATABASE_URL=postgresql://labuser:labpass@db:5432/labtest
CORS_ORIGINS=http://localhost:3000
LOG_LEVEL=INFO
```

### Backend `.env` (Production)
```env
DATABASE_URL=postgresql://prod_user:secure_password@prod-db.example.com:5432/labtest_prod
CORS_ORIGINS=https://app.example.com
LOG_LEVEL=WARNING
```

### Frontend `.env` (Development)
```env
VITE_API_URL=http://localhost:8000/api
```

### Frontend `.env` (Production)
```env
VITE_API_URL=https://api.example.com/api
```

## Setting Environment Variables

### Using .env Files (Recommended)

1. Copy the example files:
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

2. Edit the `.env` files with your configuration

3. The application will automatically load these variables

### Using Docker Compose

Environment variables can be set in `docker-compose.yml`:

```yaml
services:
  backend:
    environment:
      DATABASE_URL: postgresql://labuser:labpass@db:5432/labtest
      CORS_ORIGINS: http://localhost:3000
      LOG_LEVEL: INFO
```

### Using System Environment Variables

On Linux/Mac:
```bash
export DATABASE_URL=postgresql://labuser:labpass@localhost:5432/labtest
export CORS_ORIGINS=http://localhost:3000
```

On Windows (PowerShell):
```powershell
$env:DATABASE_URL="postgresql://labuser:labpass@localhost:5432/labtest"
$env:CORS_ORIGINS="http://localhost:3000"
```

On Windows (CMD):
```cmd
set DATABASE_URL=postgresql://labuser:labpass@localhost:5432/labtest
set CORS_ORIGINS=http://localhost:3000
```

## Security Considerations

### Development vs Production

- **Development**: Use simple passwords and localhost URLs
- **Production**: Use strong passwords, HTTPS URLs, and restrict CORS origins

### Sensitive Data

- **Never commit `.env` files to version control**
- Use `.env.example` files with placeholder values
- Store production credentials in secure secret management systems
- Rotate database passwords regularly

### CORS Configuration

- **Development**: Allow localhost origins for testing
- **Production**: Only allow your production frontend domain
- Never use `*` (wildcard) in production CORS_ORIGINS

## Troubleshooting

### Backend can't connect to database

**Symptom**: `sqlalchemy.exc.OperationalError: could not connect to server`

**Solutions**:
- Verify DATABASE_URL is correct
- Check database is running: `docker-compose ps db`
- Verify network connectivity
- Check database credentials

### Frontend can't reach API

**Symptom**: Network errors in browser console, CORS errors

**Solutions**:
- Verify VITE_API_URL is correct
- Check backend is running: `curl http://localhost:8000/health`
- Verify CORS_ORIGINS includes your frontend URL
- Check browser console for specific error messages

### Environment variables not loading

**Symptom**: Application uses default values instead of .env values

**Solutions**:
- Verify `.env` file exists in correct directory
- Check file is named exactly `.env` (not `.env.txt`)
- Restart the application after changing .env
- For Vite, ensure variables are prefixed with `VITE_`

## Additional Resources

- [FastAPI Configuration](https://fastapi.tiangolo.com/advanced/settings/)
- [Vite Environment Variables](https://vitejs.dev/guide/env-and-mode.html)
- [PostgreSQL Connection Strings](https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING)
