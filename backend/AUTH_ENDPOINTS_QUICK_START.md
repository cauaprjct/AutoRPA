# Auth Endpoints - Quick Start Guide

## 🚀 Start the Server

```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## 📖 Access Documentation

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Test Endpoints

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "Admin@123",
    "full_name": "Admin User",
    "tenant_id": "123e4567-e89b-12d3-a456-426614174000",
    "role": "admin"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "Admin@123",
    "tenant_id": "123e4567-e89b-12d3-a456-426614174000"
  }'
```

**Save the tokens from the response!**

### 3. Refresh Token

```bash
curl -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "YOUR_REFRESH_TOKEN_HERE"
  }'
```

### 4. Get Current User (Coming in Task 3.8)

```bash
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

## 📝 Notes

- **Password Requirements**: 
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one digit
  - At least one special character (!@#$%^&*(),.?":{}|<>)

- **Token Expiration**:
  - Access Token: 15 minutes
  - Refresh Token: 7 days

- **Roles Available**:
  - `admin` - Full access
  - `developer` - Create and execute workflows
  - `viewer` - Read-only access

## 🔧 Prerequisites

Before testing, ensure:
1. ✅ PostgreSQL is running
2. ✅ Database migrations are applied
3. ✅ Environment variables are configured (`.env` file)
4. ✅ Dependencies are installed (`pip install email-validator` if needed)

## 🐛 Troubleshooting

### Error: "email-validator is not installed"
```bash
pip install email-validator
```

### Error: "Database connection failed"
Check your `.env` file and ensure PostgreSQL is running:
```bash
# .env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/autorpa_studio
```

### Error: "JWT secret not configured"
Add to your `.env` file:
```bash
JWT_SECRET=your-super-secret-key-min-32-characters-long
```

## 📚 API Documentation

For detailed API documentation with request/response schemas, visit:
http://localhost:8000/docs

All endpoints include:
- Request body schemas with validation
- Response schemas with examples
- Error responses with status codes
- Interactive "Try it out" feature
