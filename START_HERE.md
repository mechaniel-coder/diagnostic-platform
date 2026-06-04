# 🚀 START HERE - Diagnostic Platform Setup Guide

## Prerequisites Check

Before you begin, make sure you have:

- [ ] Python 3.8 or higher installed
  ```bash
  python --version
  ```

- [ ] pip installed
  ```bash
  pip --version
  ```

- [ ] Node.js 16+ and npm installed (for frontend)
  ```bash
  node --version
  npm --version
  ```

## Step-by-Step Setup

### 1. Initial Setup (5 minutes)

```bash
# Run the automated setup script
python setup.py
```

This script will:
- ✓ Create secure environment configuration
- ✓ Install all backend dependencies
- ✓ Initialize the database with all tables
- ✓ Install frontend dependencies (if available)

**Expected output:** You should see "✓ Setup Complete!" message

### 2. Start the Backend (1 minute)

Open a terminal and run:

```bash
cd backend
uvicorn app.main:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
