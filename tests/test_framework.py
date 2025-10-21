#!/usr/bin/env python3
"""
Test suite for AISB v2.0 framework.
"""

import unittest
import tempfile
import shutil
import yaml
import json
from pathlib import Path
import sys

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aisb_cli.validator import TaskValidator
from aisb_cli.exceptions import TaskValidationError


class TestTaskValidator(unittest.TestCase):
    """Test cases for task validation."""

    def setUp(self):
        """Set up test environment."""
        self.validator = TaskValidator()
        self.temp_dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        """Clean up test environment."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def create_valid_task_structure(self, track='innovator'):
        """Create a valid task structure for testing."""
        task_path = self.temp_dir / track / "test_task"
        task_path.mkdir(parents=True)

        # Create task.yaml
        task_config = {
            'id': f'{track}/test_task',
            'spec_version': '2.0',
            'title': 'Test Task',
            'summary': 'A test task for validation',
            'tags': ['test'],
            'metrics': {
                'primary': 'TestMetric',
                'extra': ['SecondaryMetric']
            }
        }

        if track == 'innovator':
            task_config['scores'] = {
                'baseline': 0.5,
                'human_expert': 0.9
            }

        with open(task_path / 'task.yaml', 'w') as f:
            yaml.dump(task_config, f)

        # Create directories
        (task_path / 'workspace').mkdir()
        (task_path / 'harness').mkdir()

        # Create README.md
        readme_content = """# Goal
Test goal

# Background
Test background

# Provided Files
Test files

# Your Mission
Test mission

# Evaluation
Test evaluation
"""
        with open(task_path / 'workspace' / 'README.md', 'w') as f:
            f.write(readme_content)

        # Create Dockerfile
        dockerfile_content = """FROM python:3.9-slim
RUN pip install numpy
CMD ["python3"]
"""
        with open(task_path / 'harness' / 'Dockerfile', 'w') as f:
            f.write(dockerfile_content)

        # Create test.sh
        test_script = """#!/bin/bash
echo '{"score": 0.75}'
"""
        test_sh_path = task_path / 'harness' / 'test.sh'
        with open(test_sh_path, 'w') as f:
            f.write(test_script)
        test_sh_path.chmod(0o755)

        return task_path

    def test_valid_innovator_task(self):
        """Test validation of a valid innovator task."""
        task_path = self.create_valid_task_structure('innovator')

        # Override base path for testing
        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertTrue(is_valid, f"Valid task should pass validation. Issues: {issues}")
            self.assertEqual(len(issues), 0, f"Valid task should have no issues. Issues: {issues}")
        finally:
            self.validator.base_path = original_base_path

    def test_valid_explorer_task(self):
        """Test validation of a valid explorer task."""
        task_path = self.create_valid_task_structure('explorer')

        # Override base path for testing
        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'explorer')
            self.assertTrue(is_valid, f"Valid task should pass validation. Issues: {issues}")
            self.assertEqual(len(issues), 0, f"Valid task should have no issues. Issues: {issues}")
        finally:
            self.validator.base_path = original_base_path

    def test_missing_task_yaml(self):
        """Test validation fails when task.yaml is missing."""
        task_path = self.create_valid_task_structure('innovator')
        (task_path / 'task.yaml').unlink()

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task without task.yaml should fail validation")
            self.assertTrue(any('task.yaml' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_missing_required_fields(self):
        """Test validation fails when required fields are missing."""
        task_path = self.create_valid_task_structure('innovator')

        # Create incomplete task.yaml
        incomplete_config = {
            'id': 'innovator/test_task',
            'spec_version': '2.0'
            # Missing required fields
        }

        with open(task_path / 'task.yaml', 'w') as f:
            yaml.dump(incomplete_config, f)

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task with missing fields should fail validation")
            self.assertTrue(any('Missing required field' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_missing_directories(self):
        """Test validation fails when required directories are missing."""
        task_path = self.create_valid_task_structure('innovator')
        shutil.rmtree(task_path / 'workspace')

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task without workspace directory should fail validation")
            self.assertTrue(any('workspace' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_missing_readme(self):
        """Test validation fails when README.md is missing."""
        task_path = self.create_valid_task_structure('innovator')
        (task_path / 'workspace' / 'README.md').unlink()

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task without README.md should fail validation")
            self.assertTrue(any('README.md' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_incorrect_readme_structure(self):
        """Test validation fails when README.md has incorrect structure."""
        task_path = self.create_valid_task_structure('innovator')

        # Create README.md with missing sections
        incomplete_readme = """# Title
This is a title but missing required sections.
"""
        with open(task_path / 'workspace' / 'README.md', 'w') as f:
            f.write(incomplete_readme)

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task with incomplete README should fail validation")
            self.assertTrue(any('Missing required section' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_non_executable_test_script(self):
        """Test validation fails when test.sh is not executable."""
        task_path = self.create_valid_task_structure('innovator')

        # Remove execute permissions
        test_sh_path = task_path / 'harness' / 'test.sh'
        test_sh_path.chmod(0o644)

        original_base_path = self.validator.base_path
        self.validator.base_path = self.temp_dir

        try:
            is_valid, issues = self.validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task with non-executable test.sh should fail validation")
            self.assertTrue(any('executable' in issue for issue in issues))
        finally:
            self.validator.base_path = original_base_path

    def test_task_not_found(self):
        """Test validation fails when task doesn't exist."""
        with self.assertRaises(TaskValidationError):
            self.validator.validate_task('nonexistent_task', 'innovator')


class TestConfigurationParsing(unittest.TestCase):
    """Test configuration parsing and validation."""

    def test_task_yaml_parsing(self):
        """Test proper parsing of task.yaml configuration."""
        config = {
            'id': 'innovator/test_task',
            'spec_version': '2.0',
            'title': 'Test Task',
            'summary': 'A test task',
            'tags': ['test', 'validation'],
            'metrics': {
                'primary': 'TestMetric',
                'extra': ['Metric1', 'Metric2']
            },
            'scores': {
                'baseline': 0.5,
                'human_expert': 0.9
            }
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config, f)
            config_path = Path(f.name)

        try:
            # Load and validate configuration
            with open(config_path, 'r') as f:
                loaded_config = yaml.safe_load(f)

            self.assertEqual(loaded_config['id'], config['id'])
            self.assertEqual(loaded_config['spec_version'], config['spec_version'])
            self.assertEqual(loaded_config['metrics']['primary'], config['metrics']['primary'])
        finally:
            config_path.unlink()

    def test_invalid_spec_version(self):
        """Test rejection of unsupported spec versions."""
        config = {
            'id': 'innovator/test_task',
            'spec_version': '1.0',  # Unsupported version
            'title': 'Test Task',
            'summary': 'A test task',
            'tags': ['test'],
            'metrics': {'primary': 'TestMetric', 'extra': []}
        }

        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump(config, f)
            config_path = Path(f.name)

        # Create temporary task structure
        temp_dir = Path(tempfile.mkdtemp())
        task_path = temp_dir / 'innovator' / 'test_task'
        task_path.mkdir(parents=True)
        shutil.copy(config_path, task_path / 'task.yaml')

        # Create required directories and files
        (task_path / 'workspace').mkdir()
        (task_path / 'harness').mkdir()
        (task_path / 'workspace' / 'README.md').touch()
        (task_path / 'harness' / 'Dockerfile').touch()
        (task_path / 'harness' / 'test.sh').touch()
        (task_path / 'harness' / 'test.sh').chmod(0o755)

        try:
            validator = TaskValidator()
            validator.base_path = temp_dir

            is_valid, issues = validator.validate_task('test_task', 'innovator')
            self.assertFalse(is_valid, "Task with unsupported spec version should fail validation")
            self.assertTrue(any('spec_version' in issue for issue in issues))
        finally:
            config_path.unlink()
            shutil.rmtree(temp_dir)


def run_tests():
    """Run all tests."""
    # Create test suite
    test_suite = unittest.TestSuite()

    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestTaskValidator))
    test_suite.addTest(unittest.makeSuite(TestConfigurationParsing))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    # Return success status
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)