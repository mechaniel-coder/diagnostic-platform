"""
Check and Fix Script
Automatically detects and fixes common issues
"""
import sys
import os
import subprocess
from pathlib import Path
import secrets

def create_missing_init_files():
    """Create __init__.py files where missing"""
    backend_path = Path(__file__).parent / "backend"
    dirs_need_init = [
        "app",
        "app/api",
        "app/api/routes",
        "app/models",
        "app/schemas",
        "app/core"
    ]
    
    for dir_name in dirs_need_init:
        dir_path = backend_path / dir_name
        init_file = dir_path / "__init__.py"
        if dir_path.exists() and not init_file.exists():
            init_file.write_text("# filepath: " + str(init_file).replace("\\", "/") + "\n")
            print(f"✓ Created {init_file}")

def create_env_file():
    """Create .env file if missing"""
    env_path = Path(__file__).parent / "backend" / ".env"
    if not env_path.exists():
        secret = secrets.token_urlsafe(32)
        content = f"""DATABASE_URL=sqlite:///./app.db
SECRET_KEY={secret}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_URL=http://localhost:5173
"""
        env_path.write_text(content)
        print(f"✓ Created .env file")
        return True
    print(f"✓ .env file exists")
    return False

def main():
    print("Checking and fixing common issues...\n")
    
    # Fix 1: Create missing __init__.py files
    print("[1] Checking __init__.py files...")
    create_missing_init_files()
    
    # Fix 2: Create .env file
    print("\n[2] Checking .env file...")
    create_env_file()
    
    print("\n✓ All fixes applied!")
    print("\nNow run: EXECUTE_ALL.bat")

if __name__ == "__main__":
    main()
