"""
Setup script for Diagnostic Platform
Run this to set up the project for the first time
"""
import os
import sys
import subprocess
import secrets
from pathlib import Path

def print_step(message):
    print(f"\n{'='*60}")
    print(f"  {message}")
    print(f"{'='*60}\n")

def create_env_file():
    """Create .env file for backend if it doesn't exist"""
    backend_dir = Path(__file__).parent / "backend"
    env_file = backend_dir / ".env"
    
    if env_file.exists():
        print("✓ .env file already exists")
        return
    
    secret_key = secrets.token_urlsafe(32)
    env_content = f"""# Database
DATABASE_URL=sqlite:///./app.db

# Security
SECRET_KEY={secret_key}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
FRONTEND_URL=http://localhost:5173
"""
    
    env_file.write_text(env_content)
    print("✓ Created .env file with secure SECRET_KEY")

def install_backend():
    """Install backend dependencies"""
    print_step("Installing Backend Dependencies")
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            cwd=backend_dir,
            check=True
        )
        print("✓ Backend dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install backend dependencies: {e}")
        return False
    
    return True

def install_frontend():
    """Install frontend dependencies"""
    print_step("Installing Frontend Dependencies")
    frontend_dir = Path(__file__).parent / "frontend"
    
    if not (frontend_dir / "package.json").exists():
        print("⚠ Frontend not initialized yet. Skipping...")
        return True
    
    try:
        subprocess.run(
            ["npm", "install"],
            cwd=frontend_dir,
            check=True,
            shell=True
        )
        print("✓ Frontend dependencies installed")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install frontend dependencies: {e}")
        return False
    
    return True

def initialize_database():
    """Initialize the database"""
    print_step("Initializing Database")
    backend_dir = Path(__file__).parent / "backend"
    
    try:
        subprocess.run(
            [sys.executable, "-c", 
             "from app.database import init_db; init_db(); print('✓ Database initialized')"],
            cwd=backend_dir,
            check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to initialize database: {e}")
        return False
    
    return True

def main():
    print("\n" + "="*60)
    print("  Diagnostic Platform - Setup Script")
    print("="*60)
    
    # Step 1: Create .env file
    print_step("Step 1: Environment Configuration")
    create_env_file()
    
    # Step 2: Install backend
    print_step("Step 2: Backend Setup")
    if not install_backend():
        print("\n✗ Setup failed at backend installation")
        return 1
    
    # Step 3: Initialize database
    if not initialize_database():
        print("\n✗ Setup failed at database initialization")
        return 1
    
    # Step 4: Install frontend
    print_step("Step 3: Frontend Setup")
    if not install_frontend():
        print("\n⚠ Frontend setup failed, but you can continue with backend testing")
    
    # Success message
    print("\n" + "="*60)
    print("  ✓ Setup Complete!")
    print("="*60)
    print("\nNext steps:")
    print("  1. Start the backend:")
    print("     cd backend")
    print("     uvicorn app.main:app --reload")
    print("\n  2. In another terminal, run the test script:")
    print("     python test_quick.py")
    print("\n  3. Start the frontend (when ready):")
    print("     cd frontend")
    print("     npm run dev")
    print()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
