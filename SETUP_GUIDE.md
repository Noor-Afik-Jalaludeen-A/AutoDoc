# AutoDoc - Setup and Running Guide

This guide will help you set up and run the AutoDoc project, which automatically generates README files and documentation for GitHub repositories.

## Prerequisites

- **Python 3.10+** (for backend)
- **Node.js 16+** and **npm** (for frontend)
- **Git** (for cloning repositories)
- **Docker** (optional, for containerized setup)

## Option 1: Local Development Setup

### Backend Setup (Django)

1. **Navigate to the backend directory:**
   ```powershell
   cd autodoc\backend
   ```

2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   
   Create a `.env` file in the `backend` directory (or set environment variables):
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   USE_SQLITE=True
   OPENAI_API_KEY=your-openai-api-key-optional
   GITHUB_CLIENT_ID=your-github-client-id-optional
   GITHUB_CLIENT_SECRET=your-github-client-secret-optional
   ```
   
   **Note:** 
   - `OPENAI_API_KEY` is optional - the system will work without it but with basic README generation
   - `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` are optional for GitHub OAuth

5. **Run database migrations:**
   ```powershell
   python manage.py migrate
   ```

6. **Create a superuser (optional, for admin access):**
   ```powershell
   python manage.py createsuperuser
   ```

7. **Start the Django development server:**
   ```powershell
   python manage.py runserver 0.0.0.0:8000
   ```

   The backend will be available at `http://localhost:8000`

### Frontend Setup (React + Vite)

1. **Navigate to the frontend directory:**
   ```powershell
   cd autodoc\frontend
   ```

2. **Install Node.js dependencies:**
   ```powershell
   npm install
   ```

3. **Start the development server:**
   ```powershell
   npm run dev
   ```

   The frontend will be available at `http://localhost:5173` (or the port shown in terminal)

4. **Build for production (optional):**
   ```powershell
   npm run build
   npm run preview
   ```

## Option 2: Docker Setup (Recommended for Production)

1. **Navigate to the project root:**
   ```powershell
   cd autodoc
   ```

2. **Create a `.env` file in the root directory (optional):**
   ```env
   OPENAI_API_KEY=your-openai-api-key
   VITE_API_BASE=http://localhost:8000
   ```

3. **Build and start all services:**
   ```powershell
   docker-compose up --build
   ```

   This will:
   - Build and start the backend on `http://localhost:8000`
   - Build and start the frontend on `http://localhost:8080`

4. **Run in detached mode (background):**
   ```powershell
   docker-compose up -d
   ```

5. **Stop the services:**
   ```powershell
   docker-compose down
   ```

## Testing the API

Once the backend is running, you can test it using:

### 1. Health Check
```powershell
curl http://localhost:8000/api/health/
```

### 2. Generate Documentation for a Repository
```powershell
curl -X POST http://localhost:8000/api/generate/ `
  -H "Content-Type: application/json" `
  -d '{"repo_url": "https://github.com/username/repository.git"}'
```

### 3. Using Python requests:
```python
import requests

response = requests.post(
    'http://localhost:8000/api/generate/',
    json={'repo_url': 'https://github.com/username/repository.git'},
    headers={'Content-Type': 'application/json'}
)
print(response.json())
```

## API Endpoints

- `GET /api/health/` - Health check endpoint
- `POST /api/generate/` - Generate documentation for a repository
  - Body: `{"repo_url": "https://github.com/user/repo.git"}` or `{"local_path": "/path/to/repo"}`
- `GET /api/repositories/` - List all repositories
- `POST /api/repositories/` - Create a new repository entry
- `GET /api/repositories/{id}/` - Get repository details
- `GET /api/repositories/{id}/versions/` - Get documentation versions
- `GET /api/repositories/{id}/versions/{version_id}/` - Get specific version

## Authentication

The project uses Django REST Framework authentication. For local development, you can:
- Use session authentication
- Use GitHub OAuth (if configured)
- Use basic authentication

## Project Structure

```
autodoc/
├── backend/              # Django REST API
│   ├── api/             # Main API app
│   ├── config/          # Django settings
│   ├── manage.py        # Django management script
│   └── requirements.txt # Python dependencies
├── frontend/            # React + Vite frontend
│   ├── src/            # Source files
│   └── package.json    # Node dependencies
└── docker-compose.yml   # Docker configuration
```

## Troubleshooting

### Backend Issues

1. **Database errors:**
   ```powershell
   python manage.py migrate
   ```

2. **Port already in use:**
   - Change the port in `runserver` command: `python manage.py runserver 0.0.0.0:8001`

3. **Module not found errors:**
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

1. **Port already in use:**
   - Vite will automatically use the next available port

2. **CORS errors:**
   - Ensure backend CORS settings allow your frontend origin
   - Check `backend/config/settings.py` for `CORS_ALLOWED_ORIGINS`

### Docker Issues

1. **Container won't start:**
   ```powershell
   docker-compose down
   docker-compose up --build
   ```

2. **Permission errors (Linux/Mac):**
   - Ensure entrypoint.sh has execute permissions: `chmod +x backend/entrypoint.sh`

## Features

- ✅ Reads and analyzes all files in a repository
- ✅ Generates comprehensive README files
- ✅ Extracts code structure (functions, classes, modules)
- ✅ Supports multiple programming languages
- ✅ AI-powered documentation (with OpenAI API)
- ✅ Fallback to detailed template-based README
- ✅ Semantic search through codebase
- ✅ Conversation/Q&A about repositories

## Next Steps

1. Configure your OpenAI API key for enhanced README generation
2. Set up GitHub OAuth for authentication
3. Start analyzing repositories!

