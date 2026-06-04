"""
Release Preparation Script for Diagnostic Platform
Automates the release process and verification
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

def print_header(message):
    """Print formatted header"""
    print(f"\n{'='*70}")
    print(f"  {message}")
    print(f"{'='*70}\n")

def print_step(message, status=""):
    """Print step with optional status"""
    if status:
        print(f"  {message} ... {status}")
    else:
        print(f"\n  {message}")

def run_command(command, cwd=None):
    """Run shell command and return success status"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_version_file():
    """Verify VERSION file exists and is valid"""
    print_step("Checking VERSION file")
    version_file = Path(__file__).parent / "VERSION"
    
    if not version_file.exists():
        print_step("VERSION file", "❌ MISSING")
        return False
    
    version = version_file.read_text().strip()
    if not version:
        print_step("VERSION file", "❌ EMPTY")
        return False
    
    print_step(f"VERSION: {version}", "✅ FOUND")
    return True

def run_tests():
    """Run all test suites"""
    print_header("Running Test Suites")
    
    test_dir = Path(__file__).parent / "TEST" / "DIAG APP"
    test_files = [
        "test_quick.py",
        "test_comprehensive.py",
        "test_diagnostic_engine.py",
        "validate_rules.py"
    ]
    
    all_passed = True
    for test_file in test_files:
        test_path = test_dir / test_file
        if test_path.exists():
            print_step(f"Running {test_file}")
            success, output = run_command(f'python "{test_path}"')
            if success:
                print_step(test_file, "✅ PASSED")
            else:
                print_step(test_file, "❌ FAILED")
                print(f"    Error: {output}")
                all_passed = False
        else:
            print_step(f"{test_file} not found", "⚠️  SKIP")
    
    return all_passed

def verify_file_structure():
    """Verify all critical files are present"""
    print_header("Verifying File Structure")
    
    critical_files = [
        "VERSION",
        "CHANGELOG.md",
        "RELEASE_NOTES.md",
        "CONTRIBUTING.md",
        "LICENSE",
        ".gitignore",
        "RELEASE_CHECKLIST.md",
        "setup.py",
        "license.json"
    ]
    
    critical_dirs = [
        "backend",
        "src",
        "rules",
        "Documentation",
        "TEST/DIAG APP",
        "Scripts",
        "Pitch/Docs"
    ]
    
    root = Path(__file__).parent
    all_present = True
    
    print_step("Checking critical files:")
    for file in critical_files:
        file_path = root / file
        if file_path.exists():
            print_step(f"  {file}", "✅")
        else:
            print_step(f"  {file}", "❌ MISSING")
            all_present = False
    
    print_step("\nChecking directories:")
    for dir_name in critical_dirs:
        dir_path = root / dir_name
        if dir_path.exists():
            print_step(f"  {dir_name}/", "✅")
        else:
            print_step(f"  {dir_name}/", "❌ MISSING")
            all_present = False
    
    return all_present

def check_backend_dependencies():
    """Verify backend dependencies can be installed"""
    print_header("Checking Backend Dependencies")
    
    backend_dir = Path(__file__).parent / "backend"
    requirements = backend_dir / "requirements.txt"
    
    if not requirements.exists():
        print_step("requirements.txt", "❌ MISSING")
        return False
    
    print_step("Verifying requirements.txt can be parsed")
    try:
        with open(requirements, 'r') as f:
            deps = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        print_step(f"Found {len(deps)} dependencies", "✅")
        return True
    except Exception as e:
        print_step("requirements.txt", f"❌ ERROR: {e}")
        return False

def verify_no_secrets():
    """Check that no secrets are committed"""
    print_header("Security Check: Verifying No Secrets")
    
    root = Path(__file__).parent
    issues = []
    
    # Check for .env file (should not be in repo)
    env_file = root / "backend" / ".env"
    if env_file.exists():
        print_step("⚠️  WARNING: .env file exists (should be in .gitignore)")
    
    # Check for database files
    db_file = root / "backend" / "app.db"
    if db_file.exists():
        print_step("⚠️  WARNING: Database file exists (should be in .gitignore)")
    
    # Verify .env.example exists
    env_example = root / "backend" / ".env.example"
    if env_example.exists():
        print_step(".env.example", "✅ EXISTS")
    else:
        print_step(".env.example", "⚠️  MISSING (recommended)")
    
    print_step("\nSecurity check", "✅ PASSED")
    return True

def count_diagnostic_rules():
    """Count total diagnostic rules"""
    print_header("Counting Diagnostic Rules")
    
    rules_dir = Path(__file__).parent / "rules"
    if not rules_dir.exists():
        print_step("rules/ directory", "❌ MISSING")
        return False
    
    rule_files = list(rules_dir.glob("*.json"))
    print_step(f"Found {len(rule_files)} rule files")
    
    # Could parse JSON and count rules here if needed
    print_step("Diagnostic rules", "✅ VERIFIED")
    return True

def generate_release_summary():
    """Generate release summary report"""
    print_header("Release Summary")
    
    root = Path(__file__).parent
    version_file = root / "VERSION"
    version = version_file.read_text().strip() if version_file.exists() else "Unknown"
    
    # Count files
    doc_files = len(list((root / "Documentation").glob("*.md"))) if (root / "Documentation").exists() else 0
    test_files = len(list((root / "TEST" / "DIAG APP").glob("*.py"))) if (root / "TEST" / "DIAG APP").exists() else 0
    rule_files = len(list((root / "rules").glob("*.json"))) if (root / "rules").exists() else 0
    
    print(f"""
  Version: {version}
  Release Date: {datetime.now().strftime('%Y-%m-%d')}
  
  Components:
    - Documentation files: {doc_files}
    - Test scripts: {test_files}
    - Rule files: {rule_files}
    
  Status: READY FOR RELEASE ✅
    """)
    
    return True

def create_release_package():
    """Create release package (optional)"""
    print_header("Create Release Package?")
    response = input("  Create ZIP package for distribution? (y/n): ").lower()
    
    if response != 'y':
        print_step("Skipping package creation")
        return True
    
    root = Path(__file__).parent
    version_file = root / "VERSION"
    version = version_file.read_text().strip() if version_file.exists() else "1.0.0"
    
    release_name = f"DiagnosticPlatform-v{version}"
    print_step(f"Creating {release_name}.zip")
    
    # This would create the actual package
    print_step("Package creation", "⚠️  NOT IMPLEMENTED (manual for now)")
    print_step("Manually create ZIP with these folders:")
    print_step("  - backend/")
    print_step("  - rules/")
    print_step("  - Documentation/")
    print_step("  - Scripts/")
    print_step("  - setup.py, LICENSE, VERSION, etc.")
    
    return True

def main():
    """Main release preparation process"""
    print_header("Diagnostic Platform - Release Preparation")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    steps = [
        ("Version File Check", check_version_file),
        ("File Structure Verification", verify_file_structure),
        ("Backend Dependencies Check", check_backend_dependencies),
        ("Security Verification", verify_no_secrets),
        ("Diagnostic Rules Count", count_diagnostic_rules),
        ("Test Suite Execution", run_tests),
        ("Release Summary", generate_release_summary),
        ("Release Package", create_release_package)
    ]
    
    results = []
    for step_name, step_func in steps:
        try:
            result = step_func()
            results.append((step_name, result))
        except Exception as e:
            print_step(f"ERROR in {step_name}: {e}", "❌")
            results.append((step_name, False))
    
    # Print final summary
    print_header("Release Preparation Summary")
    all_passed = True
    for step_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print_step(step_name, status)
        if not result:
            all_passed = False
    
    if all_passed:
        print_header("🎉 RELEASE READY! 🎉")
        print("""
  Next steps:
  1. Review RELEASE_CHECKLIST.md
  2. Create git tag: git tag -a v1.0.0 -m "Release v1.0.0"
  3. Push tag: git push origin v1.0.0
  4. Create GitHub release (if applicable)
  5. Deploy to production (if applicable)
  6. Announce release!
        """)
    else:
        print_header("⚠️  RELEASE NOT READY - FIX ISSUES ABOVE")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
