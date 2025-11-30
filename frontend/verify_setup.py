#!/usr/bin/env python3
"""
Verification script for Sprint 8 setup
Checks that all components are properly configured
"""

import os
import sys
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists"""
    if Path(filepath).exists():
        print(f"✓ {description}")
        return True
    else:
        print(f"✗ {description} - MISSING")
        return False


def check_directory_exists(dirpath, description):
    """Check if a directory exists"""
    if Path(dirpath).is_dir():
        print(f"✓ {description}")
        return True
    else:
        print(f"✗ {description} - MISSING")
        return False


def check_import(module_path, description):
    """Check if a module can be imported"""
    try:
        parts = module_path.split(".")
        module = __import__(module_path)
        for part in parts[1:]:
            module = getattr(module, part)
        print(f"✓ {description}")
        return True
    except ImportError as e:
        print(f"✗ {description} - {e}")
        return False


def main():
    """Run all verification checks"""
    print("=" * 60)
    print("SPRINT 8 SETUP VERIFICATION")
    print("=" * 60)
    print()
    
    checks_passed = 0
    total_checks = 0
    
    # Change to frontend directory
    os.chdir(Path(__file__).parent)
    
    print("1. File Structure Checks")
    print("-" * 60)
    
    files = [
        ("config.py", "Configuration module"),
        ("app.py", "Main application"),
        ("requirements.txt", "Dependencies file"),
        ("pytest.ini", "Test configuration"),
        ("README.md", "Documentation"),
        (".env.example", "Environment template"),
    ]
    
    for filepath, desc in files:
        total_checks += 1
        if check_file_exists(filepath, desc):
            checks_passed += 1
    
    print()
    print("2. Directory Structure Checks")
    print("-" * 60)
    
    directories = [
        ("api", "API client package"),
        ("api/services", "Service wrappers"),
        ("components", "UI components"),
        ("pages", "Page layouts"),
        ("callbacks", "Dash callbacks"),
        ("store", "State management"),
        ("utils", "Utilities"),
        ("websocket", "WebSocket client"),
    ]
    
    for dirpath, desc in directories:
        total_checks += 1
        if check_directory_exists(dirpath, desc):
            checks_passed += 1
    
    print()
    print("3. Module Import Checks")
    print("-" * 60)
    
    # Add parent directory to path for imports
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    modules = [
        ("frontend.config", "FrontendConfig"),
        ("frontend.app", "Dash app creation"),
        ("frontend.api.client", "API client"),
        ("frontend.api.services.data_service", "DataService"),
        ("frontend.api.services.model_service", "ModelService"),
        ("frontend.api.services.job_service", "JobService"),
        ("frontend.api.services.prediction_service", "PredictionService"),
        ("frontend.components.navbar", "Navbar component"),
    ]
    
    for module_path, desc in modules:
        total_checks += 1
        if check_import(module_path, desc):
            checks_passed += 1
    
    print()
    print("4. Test File Checks")
    print("-" * 60)
    
    test_files = [
        ("../tests/frontend/conftest.py", "Test fixtures"),
        ("../tests/frontend/test_config.py", "Config tests"),
        ("../tests/frontend/test_app_structure.py", "App structure tests"),
        ("../tests/frontend/api/test_api_client.py", "API client tests"),
        ("../tests/frontend/api/test_services.py", "Service tests"),
        ("../tests/frontend/components/test_navbar.py", "Navbar tests"),
    ]
    
    for filepath, desc in test_files:
        total_checks += 1
        if check_file_exists(filepath, desc):
            checks_passed += 1
    
    print()
    print("=" * 60)
    print(f"VERIFICATION RESULTS: {checks_passed}/{total_checks} checks passed")
    print("=" * 60)
    
    if checks_passed == total_checks:
        print()
        print("✓ ALL CHECKS PASSED!")
        print()
        print("Sprint 8 setup is complete and verified.")
        print()
        print("Next steps:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Copy .env.example to .env and configure")
        print("  3. Run tests: ./run_tests.sh")
        print("  4. Start app: python app.py")
        print()
        return 0
    else:
        print()
        print("✗ Some checks failed. Please review the output above.")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())

