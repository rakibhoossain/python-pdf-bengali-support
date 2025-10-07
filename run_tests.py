#!/usr/bin/env python3
"""
Test runner script for the PDF Generation Microservice
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print('='*60)
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✓ SUCCESS")
        if result.stdout:
            print("STDOUT:")
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("✗ FAILED")
        print(f"Exit code: {e.returncode}")
        if e.stdout:
            print("STDOUT:")
            print(e.stdout)
        if e.stderr:
            print("STDERR:")
            print(e.stderr)
        return False


def main():
    """Main test runner"""
    print("PDF Generation Microservice - Test Suite")
    print("=" * 60)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Warning: No virtual environment detected")
        print("   Consider running: python -m venv venv && source venv/bin/activate")
    
    success_count = 0
    total_tests = 0
    
    # Test 1: Install dependencies
    total_tests += 1
    if run_command("pip install -r requirements.txt", "Installing dependencies"):
        success_count += 1
    
    # Test 2: Run unit tests
    total_tests += 1
    if run_command("python -m pytest tests/ -v", "Running unit tests"):
        success_count += 1
    
    # Test 3: Check code style (if flake8 is available)
    try:
        subprocess.run("flake8 --version", shell=True, check=True, capture_output=True)
        total_tests += 1
        if run_command("flake8 src/ --max-line-length=120 --ignore=E501,W503", "Checking code style"):
            success_count += 1
    except subprocess.CalledProcessError:
        print("\n📝 Note: flake8 not available, skipping code style check")
        print("   Install with: pip install flake8")
    
    # Test 4: Start server in background and test API
    print(f"\n{'='*60}")
    print("Starting server for API tests...")
    print('='*60)
    
    try:
        # Start server in background
        server_process = subprocess.Popen(
            [sys.executable, "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a bit for server to start
        import time
        time.sleep(3)
        
        # Check if server is running
        if server_process.poll() is None:
            print("✓ Server started successfully")
            
            # Run API tests
            total_tests += 1
            if run_command("python examples/test_api.py", "Running API integration tests"):
                success_count += 1
        else:
            print("✗ Server failed to start")
            stdout, stderr = server_process.communicate()
            if stdout:
                print("STDOUT:", stdout.decode())
            if stderr:
                print("STDERR:", stderr.decode())
        
        # Stop server
        if server_process.poll() is None:
            server_process.terminate()
            server_process.wait(timeout=5)
            print("✓ Server stopped")
    
    except Exception as e:
        print(f"✗ API test failed: {e}")
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print('='*60)
    print(f"Tests passed: {success_count}/{total_tests}")
    
    if success_count == total_tests:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
