#!/usr/bin/env python3
"""
Quick test to verify AISB framework components.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported."""
    try:
        print("Testing imports...")

        # Test standard library imports
        import yaml
        import json
        import argparse
        print("✓ Standard library imports successful")

        # Test if we can import our modules
        sys.path.insert(0, str(Path(__file__).parent))

        from aisb_cli.exceptions import AISBError, TaskValidationError
        print("✓ Exception classes imported successfully")

        try:
            import docker
            print("✓ Docker module available")
        except ImportError:
            print("⚠ Docker module not available - install with: pip install docker")

        return True

    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_task_structure():
    """Test if task structure is correct."""
    print("\nTesting task structure...")

    innovator_task = Path("tracks/innovator/embodied_navigation_v1")
    explorer_task = Path("tracks/explorer/scientific_discovery_v1")

    # Check innovator task
    if innovator_task.exists():
        required_files = [
            "task.yaml",
            "workspace/README.md",
            "harness/Dockerfile",
            "harness/test.sh"
        ]

        missing = []
        for file_path in required_files:
            if not (innovator_task / file_path).exists():
                missing.append(file_path)

        if missing:
            print(f"⚠ Innovator task missing files: {missing}")
        else:
            print("✓ Innovator task structure complete")
    else:
        print("⚠ Innovator task directory not found")

    # Check explorer task
    if explorer_task.exists():
        required_files = [
            "task.yaml",
            "workspace/README.md",
            "workspace/baseline/run.sh",
            "workspace/proposal/run.sh",
            "harness/Dockerfile",
            "harness/test.sh"
        ]

        missing = []
        for file_path in required_files:
            if not (explorer_task / file_path).exists():
                missing.append(file_path)

        if missing:
            print(f"⚠ Explorer task missing files: {missing}")
        else:
            print("✓ Explorer task structure complete")
    else:
        print("⚠ Explorer task directory not found")

def test_yaml_files():
    """Test if YAML files are valid."""
    print("\nTesting YAML files...")

    yaml_files = [
        "tracks/innovator/embodied_navigation_v1/task.yaml",
        "tracks/explorer/scientific_discovery_v1/task.yaml"
    ]

    for yaml_file in yaml_files:
        try:
            with open(yaml_file, 'r') as f:
                content = f.read()
                import yaml
                data = yaml.safe_load(content)
            print(f"✓ {yaml_file} is valid YAML")
        except Exception as e:
            print(f"⚠ {yaml_file} YAML error: {e}")

def test_executable_permissions():
    """Test if shell scripts have execute permissions."""
    print("\nTesting executable permissions...")

    shell_scripts = [
        "tracks/innovator/embodied_navigation_v1/harness/test.sh",
        "tracks/explorer/scientific_discovery_v1/harness/test.sh",
        "tracks/explorer/scientific_discovery_v1/workspace/baseline/run.sh",
        "tracks/explorer/scientific_discovery_v1/workspace/proposal/run.sh"
    ]

    for script in shell_scripts:
        if os.path.exists(script):
            if os.access(script, os.X_OK):
                print(f"✓ {script} is executable")
            else:
                print(f"⚠ {script} is not executable")
                # Try to make it executable
                os.chmod(script, 0o755)
                if os.access(script, os.X_OK):
                    print(f"  → Fixed: Made {script} executable")
                else:
                    print(f"  → Failed to make {script} executable")

def main():
    """Run all quick tests."""
    print("AISB Framework Quick Test")
    print("=" * 50)

    # Run tests
    test_imports()
    test_task_structure()
    test_yaml_files()
    test_executable_permissions()

    print("\n" + "=" * 50)
    print("Quick test completed!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Install Docker for task execution")
    print("3. Run validation: python aisb_cli.py validate --name embodied_navigation_v1 --track innovator")
    print("4. Run task: python aisb_cli.py run --track innovator --name embodied_navigation_v1 --agent-entrypoint example_agents/simple_navigation_agent.py:SimpleNavigationAgent")

if __name__ == "__main__":
    main()