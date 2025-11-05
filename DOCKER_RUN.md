# Running AutoDoc with Docker

## Quick Start (No venv needed!)

### Step 1: Navigate to project root
```powershell
cd autodoc
```

### Step 2: Build and run with Docker
```powershell
docker-compose up --build
```

That's it! The application will be available at:
- **Backend API:** http://localhost:8000
- **Frontend:** http://localhost:8080

## What happens automatically:

1. Docker builds the backend container (installs all Python dependencies)
2. Docker builds the frontend container (installs Node.js dependencies)
3. Database migrations run automatically
4. Backend starts with Gunicorn
5. Frontend is served with Nginx

## Optional: Set environment variables

Create a `.env` file in the `autodoc` directory (optional):

```env
OPENAI_API_KEY=your-key-here
VITE_API_BASE=http://localhost:8000
```

## Docker Commands

### Start services (in background):
```powershell
docker-compose up -d
```

### View logs:
```powershell
docker-compose logs -f
```

### Stop services:
```powershell
docker-compose down
```

### Rebuild after code changes:
```powershell
docker-compose up --build
```

### Clean rebuild (remove old containers):
```powershell
docker-compose down
docker-compose up --build --force-recreate
```

## Troubleshooting

### Port already in use:
- Change ports in `docker-compose.yml`:
  ```yaml
  ports:
    - "8001:8000"  # Change 8000 to 8001
  ```

### Container won't start:
```powershell
docker-compose down
docker-compose up --build
```

### View backend logs:
```powershell
docker-compose logs backend
```

### View frontend logs:
```powershell
docker-compose logs frontend
```

### Access backend container shell:
```powershell
docker-compose exec backend sh
```

### Run Django commands:
```powershell
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser
```

## Testing the API

Once running, test the health endpoint:
```powershell
curl http://localhost:8000/api/health/
```

Or open in browser: http://localhost:8000/api/health/

## No venv needed!

With Docker, all dependencies are installed inside the containers. You don't need:
- ❌ Python virtual environment
- ❌ Node.js installed locally
- ❌ Manual dependency installation

Everything is handled by Docker!

