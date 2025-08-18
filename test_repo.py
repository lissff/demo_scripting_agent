#!/usr/bin/env python3
"""
Test script to verify the repository structure and functionality.
"""

import os
import sys
import json
from pathlib import Path

def test_repository_structure():
    """Test if the repository has the correct structure."""
    print("🧪 Testing Repository Structure...")
    
    # Check if we're in the right directory
    current_dir = Path.cwd()
    print(f"📍 Current directory: {current_dir}")
    
    # Check if .git exists
    if (current_dir / ".git").exists():
        print("✅ Git repository found")
    else:
        print("❌ Git repository not found")
        return False
    
    # Check essential files
    essential_files = [
        "README.md",
        "GETTING_STARTED.md", 
        "requirements.txt",
        "PRPs/script_generation_prp.md"
    ]
    
    missing_files = []
    for file_path in essential_files:
        if (current_dir / file_path).exists():
            print(f"✅ {file_path} found")
        else:
            print(f"❌ {file_path} missing")
            missing_files.append(file_path)
    
    # Check directories
    essential_dirs = ["PRPs", "examples"]
    for dir_name in essential_dirs:
        if (current_dir / dir_name).is_dir():
            print(f"✅ {dir_name}/ directory found")
        else:
            print(f"❌ {dir_name}/ directory missing")
            missing_files.append(dir_name)
    
    if missing_files:
        print(f"❌ Missing files/directories: {missing_files}")
        return False
    
    print("✅ Repository structure is correct!")
    return True

def test_python_environment():
    """Test if the Python environment is working."""
    print("\n🐍 Testing Python Environment...")
    
    # Check Python version
    python_version = sys.version_info
    print(f"📍 Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major == 3 and python_version.minor >= 8:
        print("✅ Python version meets requirements (3.8+)")
    else:
        print("❌ Python version too old (need 3.8+)")
        return False
    
    # Test basic imports
    try:
        import json
        print("✅ JSON module available")
    except ImportError:
        print("❌ JSON module not available")
        return False
    
    try:
        import os
        print("✅ OS module available")
    except ImportError:
        print("❌ OS module not available")
        return False
    
    try:
        import pathlib
        print("✅ Pathlib module available")
    except ImportError:
        print("❌ Pathlib module not available")
        return False
    
    print("✅ Python environment is working!")
    return True

def test_file_contents():
    """Test if key files have valid content."""
    print("\n📄 Testing File Contents...")
    
    # Test README.md
    try:
        with open("README.md", "r", encoding="utf-8") as f:
            content = f.read()
            if "Luxury Sales Scripting Agent" in content:
                print("✅ README.md has correct content")
            else:
                print("❌ README.md content seems incorrect")
                return False
    except Exception as e:
        print(f"❌ Error reading README.md: {e}")
        return False
    
    # Test PRP file
    try:
        with open("PRPs/script_generation_prp.md", "r", encoding="utf-8") as f:
            content = f.read()
            if "Script Generation Pipeline" in content:
                print("✅ PRP file has correct content")
            else:
                print("❌ PRP file content seems incorrect")
                return False
    except Exception as e:
        print(f"❌ Error reading PRP file: {e}")
        return False
    
    # Test requirements.txt
    try:
        with open("requirements.txt", "r", encoding="utf-8") as f:
            content = f.read()
            if "streamlit" in content and "pydantic" in content:
                print("✅ requirements.txt has correct dependencies")
            else:
                print("❌ requirements.txt seems incomplete")
                return False
    except Exception as e:
        print(f"❌ Error reading requirements.txt: {e}")
        return False
    
    print("✅ File contents are valid!")
    return True

def test_context_engineering_ready():
    """Test if the repository is ready for context engineering."""
    print("\n🎯 Testing Context Engineering Readiness...")
    
    # Check if PRP file is comprehensive
    try:
        with open("PRPs/script_generation_prp.md", "r", encoding="utf-8") as f:
            content = f.read()
            
            required_sections = [
                "name:", "description:", "## Goal", "### Success Criteria",
                "## Implementation Plan", "## Validation Gates"
            ]
            
            missing_sections = []
            for section in required_sections:
                if section in content:
                    print(f"✅ {section} found in PRP")
                else:
                    print(f"❌ {section} missing from PRP")
                    missing_sections.append(section)
            
            if missing_sections:
                print(f"❌ PRP is missing sections: {missing_sections}")
                return False
            
            print("✅ PRP file is comprehensive and ready!")
            return True
            
    except Exception as e:
        print(f"❌ Error testing PRP: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing Luxury Sales Agent Repository...\n")
    
    tests = [
        test_repository_structure,
        test_python_environment,
        test_file_contents,
        test_context_engineering_ready
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with error: {e}\n")
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Repository is ready for context engineering!")
        print("\n🚀 Next steps:")
        print("1. Read README.md to understand the project")
        print("2. Follow GETTING_STARTED.md for implementation")
        print("3. Use the PRP file to start development")
        return True
    else:
        print("❌ Some tests failed. Please fix the issues before proceeding.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
