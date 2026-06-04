"""
System Diagnostic Script
Checks if everything is set up correctly before running tests
"""
import sys
import os
import subprocess
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def check_python():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"{Colors.GREEN}✓{Colors.END} Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.END} Python version too old. Need 3.8+, have {version.major}.{version.minor}")
        return False

def check_pip():
    """Check if pip is installed"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"{Colors.GREEN}✓{Colors.END} pip installed - OK")
            return True
        else:
            print(f"{Colors.RED}✗{Colors.END} pip not found")
            return False
    except Exception as e:
        print(f"{Colors.RED}✗{Colors.END} Error checking pip: {e}")
        return False

def check_venv():
    """Check if virtual environment exists"""
    venv_path = Path(__file__).parent / "backend" / "venv"
    if venv_path.exists():
        print(f"{Colors.GREEN}✓{Colors.END} Virtual environment exists")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Virtual environment not found - will be created")
        return False

def check_requirements():
    """Check if requirements.txt exists"""
    req_path = Path(__file__).parent / "backend" / "requirements.txt"
    if req_path.exists():
        print(f"{Colors.GREEN}✓{Colors.END} requirements.txt found")
        return True
    else:
        print(f"{Colors.RED}✗{Colors.END} requirements.txt missing")
        return False

def check_backend_structure():
    """Check if backend structure exists"""
    backend_path = Path(__file__).parent / "backend"
    required_dirs = ["app", "app/api", "app/models", "app/schemas", "app/core"]
    required_files = [
        "app/__init__.py",
        "app/main.py",
        "app/database.py"
    ]
    
    all_ok = True
    for dir_name in required_dirs:
        dir_path = backend_path / dir_name
        if dir_path.exists():
            print(f"{Colors.GREEN}✓{Colors.END} {dir_name}/ exists")
        else:
            print(f"{Colors.RED}✗{Colors.END} {dir_name}/ missing")
            all_ok = False
    
    for file_name in required_files:
        file_path = backend_path / file_name
        if file_path.exists():
            print(f"{Colors.GREEN}✓{Colors.END} {file_name} exists")
        else:
            print(f"{Colors.RED}✗{Colors.END} {file_name} missing")
            all_ok = False
    
    return all_ok

def check_env_file():
    """Check if .env file exists"""
    env_path = Path(__file__).parent / "backend" / ".env"
    if env_path.exists():
        print(f"{Colors.GREEN}✓{Colors.END} .env file exists")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} .env file not found - will be created")
        return False

def check_database():
    """Check if database file exists"""
    db_path = Path(__file__).parent / "backend" / "app.db"
    if db_path.exists():
        print(f"{Colors.GREEN}✓{Colors.END} Database file exists")
        return True
    else:
        print(f"{Colors.YELLOW}⚠{Colors.END} Database not initialized - will be created")
        return False

def main():
    print(f"\n{Colors.BLUE}{'='*60}")
    print("  Diagnostic Platform - System Check")
    print(f"{'='*60}{Colors.END}\n")
    
    checks = {
        "Python version": check_python(),
        "pip installed": check_pip(),
        "Virtual environment": check_venv(),
        "requirements.txt": check_requirements(),
        "Backend structure": check_backend_structure(),
        ".env file": check_env_file(),
        "Database": check_database()
    }
    
    print(f"\n{Colors.BLUE}{'='*60}")
    print("  Summary")
    print(f"{'='*60}{Colors.END}\n")
    
    critical_passed = checks["Python version"] and checks["pip installed"] and checks["Backend structure"]
    
    if critical_passed:
        print(f"{Colors.GREEN}✓ All critical checks passed!{Colors.END}\n")
        print("Ready to run setup. Execute:")
        print(f"  {Colors.YELLOW}run_setup.bat{Colors.END} (Windows)")
        print(f"  or")
        print(f"  {Colors.YELLOW}python setup.py{Colors.END} (All platforms)\n")
        return 0
    else:
        print(f"{Colors.RED}✗ Some critical checks failed{Colors.END}\n")
        print("Please fix the issues above before continuing.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
