"""
Task validator for AISB framework.

This module validates that tasks conform to the AISB v2.0 specification.
"""

import os
import yaml
from pathlib import Path
from typing import Tuple, List

from .exceptions import TaskValidationError


class TaskValidator:
    """Validates AISB benchmark tasks."""

    REQUIRED_TASK_YAML_FIELDS = ['id', 'spec_version', 'title', 'summary', 'tags', 'metrics']
    REQUIRED_DIRECTORY_STRUCTURE = ['workspace', 'harness']
    REQUIRED_HARNESS_FILES = ['Dockerfile', 'test.sh']

    def __init__(self):
        self.base_path = Path("tracks")

    def validate_task(self, task_name: str, track: str = None) -> Tuple[bool, List[str]]:
        """
        Validate a task's structure and configuration.

        Args:
            task_name: Name of the task to validate
            track: Optional track name (innovator/explorer)

        Returns:
            Tuple of (is_valid, list_of_issues)

        Raises:
            TaskNotFoundError: If the task cannot be found
        """
        issues = []

        # Find the task directory
        task_path = self._find_task_path(task_name, track)
        if not task_path:
            if track:
                raise TaskNotFoundError(f"Task '{track}/{task_name}' not found")
            else:
                raise TaskNotFoundError(f"Task '{task_name}' not found in any track")

        # Validate directory structure
        structure_issues = self._validate_directory_structure(task_path)
        issues.extend(structure_issues)

        # Validate task.yaml
        if (task_path / "task.yaml").exists():
            yaml_issues = self._validate_task_yaml(task_path / "task.yaml")
            issues.extend(yaml_issues)
        else:
            issues.append("Missing required file: task.yaml")

        # Validate harness components
        harness_issues = self._validate_harness(task_path / "harness")
        issues.extend(harness_issues)

        # Validate workspace
        workspace_issues = self._validate_workspace(task_path / "workspace")
        issues.extend(workspace_issues)

        # Track-specific validation
        track_issues = self._validate_track_specific(task_path, track)
        issues.extend(track_issues)

        return len(issues) == 0, issues

    def _find_task_path(self, task_name: str, track: str = None) -> Path:
        """Find the task directory path."""
        if track:
            task_path = self.base_path / track / task_name
            if task_path.exists():
                return task_path
        else:
            # Search in both tracks
            for possible_track in ['innovator', 'explorer']:
                task_path = self.base_path / possible_track / task_name
                if task_path.exists():
                    return task_path
        return None

    def _validate_directory_structure(self, task_path: Path) -> List[str]:
        """Validate required directory structure."""
        issues = []

        for required_dir in self.REQUIRED_DIRECTORY_STRUCTURE:
            if not (task_path / required_dir).is_dir():
                issues.append(f"Missing required directory: {required_dir}")

        return issues

    def _validate_task_yaml(self, yaml_path: Path) -> List[str]:
        """Validate task.yaml configuration."""
        issues = []

        try:
            with open(yaml_path, 'r') as f:
                config = yaml.safe_load(f)

            # Check required fields
            for field in self.REQUIRED_TASK_YAML_FIELDS:
                if field not in config:
                    issues.append(f"Missing required field in task.yaml: {field}")

            # Validate spec_version
            if 'spec_version' in config and config['spec_version'] != '2.0':
                issues.append(f"Unsupported spec_version: {config['spec_version']}. Expected: 2.0")

            # Validate ID format
            if 'id' in config:
                task_id = config['id']
                if '/' not in task_id or task_id.count('/') != 1:
                    issues.append(f"Invalid task ID format: {task_id}. Expected format: <track>/<name>")

            # Validate metrics
            if 'metrics' in config:
                metrics = config['metrics']
                if 'primary' not in metrics:
                    issues.append("Missing 'primary' metric in metrics configuration")

        except yaml.YAMLError as e:
            issues.append(f"Invalid YAML in task.yaml: {e}")
        except Exception as e:
            issues.append(f"Error reading task.yaml: {e}")

        return issues

    def _validate_harness(self, harness_path: Path) -> List[str]:
        """Validate harness directory and files."""
        issues = []

        if not harness_path.exists():
            return ["Missing harness directory"]

        # Check required files
        for required_file in self.REQUIRED_HARNESS_FILES:
            file_path = harness_path / required_file
            if not file_path.exists():
                issues.append(f"Missing required harness file: {required_file}")
            elif required_file == 'test.sh' and not os.access(file_path, os.X_OK):
                issues.append(f"test.sh must be executable: {file_path}")

        # Validate Dockerfile
        dockerfile_path = harness_path / "Dockerfile"
        if dockerfile_path.exists():
            try:
                with open(dockerfile_path, 'r') as f:
                    content = f.read()
                    if 'FROM' not in content:
                        issues.append("Dockerfile must contain a FROM instruction")
            except Exception as e:
                issues.append(f"Error reading Dockerfile: {e}")

        return issues

    def _validate_workspace(self, workspace_path: Path) -> List[str]:
        """Validate workspace directory."""
        issues = []

        if not workspace_path.exists():
            return ["Missing workspace directory"]

        # Check for README.md
        readme_path = workspace_path / "README.md"
        if not readme_path.exists():
            issues.append("Missing workspace/README.md")

        # Validate README.md structure if it exists
        if readme_path.exists():
            readme_issues = self._validate_readme(readme_path)
            issues.extend(readme_issues)

        return issues

    def _validate_readme(self, readme_path: Path) -> List[str]:
        """Validate README.md structure."""
        issues = []

        try:
            with open(readme_path, 'r') as f:
                content = f.read()

            required_sections = ['# Goal', '# Background', '# Provided Files', '# Your Mission', '# Evaluation']

            for section in required_sections:
                if section not in content:
                    issues.append(f"README.md missing required section: {section}")

        except Exception as e:
            issues.append(f"Error reading README.md: {e}")

        return issues

    def _validate_track_specific(self, task_path: Path, track: str = None) -> List[str]:
        """Validate track-specific requirements."""
        issues = []

        if not track:
            # Try to infer track from path
            if 'innovator' in str(task_path):
                track = 'innovator'
            elif 'explorer' in str(task_path):
                track = 'explorer'

        if track == 'innovator':
            # Check for baseline implementation
            src_path = task_path / "workspace" / "src"
            if not src_path.exists():
                issues.append("Innovator track tasks should include baseline code in workspace/src")

        elif track == 'explorer':
            # Check for benchmark API (optional)
            benchmark_api_path = task_path / "workspace" / "benchmark_api"
            if not benchmark_api_path.exists():
                # This is just a warning, not an error
                pass

        return issues