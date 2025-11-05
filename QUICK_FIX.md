# Quick Fix Guide

## Error: ModuleNotFoundError: No module named 'environ'

This error occurs because Python dependencies are not installed. Here's how to fix it:

### Solution 1: Install Dependencies (Recommended)

1. **Navigate to backend directory:**
   ```powershell
   cd autodoc\backend
   ```

2. **Activate virtual environment (if you have one):**
   ```powershell
   venv\Scripts\activate
   ```

3. **Install all dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Verify installation:**
   ```powershell
   python manage.py check
   ```

### Solution 2: Create Virtual Environment First

If you don't have a virtual environment:

1. **Navigate to backend directory:**
   ```powershell
   cd autodoc\backend
   ```

2. **Create virtual environment:**
   ```powershell
   python -m venv venv
   ```

3. **Activate it:**
   ```powershell
   venv\Scripts\activate
   ```

4. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

5. **Run migrations:**
   ```powershell
   python manage.py migrate
   ```

6. **Test the server:**
   ```powershell
   python manage.py runserver
   ```

## Common Issues and Fixes

### Issue: "Import could not be resolved" warnings in IDE
- **Cause:** IDE doesn't see installed packages
- **Fix:** Install dependencies in your virtual environment, then restart IDE

### Issue: Port already in use
- **Fix:** Use a different port: `python manage.py runserver 8001`

### Issue: Database errors
- **Fix:** Run migrations: `python manage.py migrate`

### Issue: CORS errors
- **Fix:** Check `CORS_ALLOW_ALL_ORIGINS` setting in `config/settings.py`

## Verification

After installing dependencies, verify everything works:

```powershell
# Check Django configuration
python manage.py check

# Create superuser (optional)
python manage.py createsuperuser

# Start server
python manage.py runserver
```

The server should start on `http://127.0.0.1:8000`

