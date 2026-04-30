# Environment Setup Quick Start

This guide will help you quickly set up environment variables for local development.

## 🚀 Quick Setup (5 minutes)

### Step 1: Backend Environment Variables

```bash
cd backend
cp .env.example .env
```

The `.env` file is already configured with sensible defaults for local development. You're ready to go! 🎉

**Optional:** If you want to use AI features, add your LLM API key:
```bash
# Edit backend/.env
LLM_API_KEY=your-api-key-here
```

### Step 2: Frontend Environment Variables

```bash
cd frontend
cp .env.example .env.local
```

The `.env.local` file is already configured with sensible defaults for local development. You're ready to go! 🎉

### Step 3: Verify Configuration

**Backend:**
```bash
cd backend
python -c "from src.infrastructure.config.settings import settings; print('✅ Backend settings OK')"
```

**Frontend:**
```bash
cd frontend
npm run build
# If build succeeds, environment variables are valid ✅
```

## 🔧 What's Already Configured

### Backend (`.env`)
- ✅ PostgreSQL database connection
- ✅ Redis connection
- ✅ JWT authentication (development secret)
- ✅ CORS for localhost:3000
- ✅ File upload settings
- ✅ Execution engine settings
- ✅ Playwright browser automation

### Frontend (`.env.local`)
- ✅ Backend API URL (localhost:8000)
- ✅ WebSocket URL
- ✅ All feature flags enabled
- ✅ File upload limits
- ✅ WebSocket reconnection settings

## 🐳 Docker Setup

If you're using Docker Compose, the environment variables are automatically loaded:

```bash
docker-compose up
```

That's it! The containers will use the `.env` files you created.

## 🔐 Production Setup

For production deployment, you MUST change these values:

1. **Generate a strong JWT secret:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   
2. **Update backend/.env:**
   ```bash
   JWT_SECRET=<generated-secret-from-step-1>
   ENVIRONMENT=production
   LOG_LEVEL=INFO
   DATABASE_URL=<your-production-database-url>
   REDIS_URL=<your-production-redis-url>
   FRONTEND_URL=https://your-domain.com
   BACKEND_URL=https://api.your-domain.com
   ```

3. **Update frontend/.env.local:**
   ```bash
   NEXT_PUBLIC_BACKEND_URL=https://api.your-domain.com
   NEXT_PUBLIC_WS_URL=wss://api.your-domain.com
   NEXT_PUBLIC_FRONTEND_URL=https://your-domain.com
   NEXT_PUBLIC_ENVIRONMENT=production
   ```

## 📚 Full Documentation

For complete documentation of all environment variables, see [ENV_VARIABLES.md](./ENV_VARIABLES.md).

## ❓ Troubleshooting

### Backend won't start

**Error:** `ValidationError: JWT_SECRET must be at least 32 characters`

**Fix:** Your JWT_SECRET is too short. Generate a new one:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Frontend build fails

**Error:** `Invalid environment variables`

**Fix:** Make sure you copied `.env.example` to `.env.local`:
```bash
cd frontend
cp .env.example .env.local
```

### CORS errors

**Error:** `Access to XMLHttpRequest blocked by CORS policy`

**Fix:** Make sure `CORS_ORIGINS` in `backend/.env` includes `http://localhost:3000`:
```bash
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## 🎯 Next Steps

1. ✅ Environment variables configured
2. 🚀 Start the development servers:
   ```bash
   # Terminal 1: Backend
   cd backend
   uvicorn src.main:app --reload
   
   # Terminal 2: Frontend
   cd frontend
   npm run dev
   ```

3. 🌐 Open your browser:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 💡 Pro Tips

- **Auto-reload:** Both backend and frontend have hot-reload enabled in development
- **Type safety:** Frontend env variables are type-checked at build time
- **Validation:** Backend env variables are validated at startup
- **Security:** Never commit `.env` or `.env.local` files to Git (they're already in `.gitignore`)

Happy coding! 🎉
