"""
Task runner for AISB framework.

This module handles the execution of benchmark tasks using Docker containers
with strict sandboxing according to AISB v2.0 specification.
"""

import json
import os
import sys
import time
import tempfile
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import docker
import logging

from .exceptions import DockerError, AgentExecutionError, EvaluationError, TaskNotFoundError


class TaskRunner:
    """Runs AISB benchmark tasks with Docker sandboxing."""

    def __init__(self):
        self.docker_client = docker.from_env()
        self.logger = logging.getLogger(__name__)

    def run_task(self, track: str, task_name: str, agent_entrypoint: str, timeout: int) -> Dict[str, Any]:
        """
        Run a benchmark task.

        Args:
            track: Track name (innovator or explorer)
            task_name: Name of the task
            agent_entrypoint: Path to agent script and class (format: path/to/script.py:ClassName)
            timeout: Timeout in seconds

        Returns:
            Dictionary containing evaluation results

        Raises:
            TaskNotFoundError: If task cannot be found
            DockerError: If Docker operations fail
            AgentExecutionError: If agent execution fails
            EvaluationError: If evaluation fails
        """
        task_path = Path(f"tracks/{track}/{task_name}")
        if not task_path.exists():
            raise TaskNotFoundError(f"Task {track}/{task_name} not found")

        # Parse agent entrypoint
        agent_script, agent_class = self._parse_agent_entrypoint(agent_entrypoint)

        # Build Docker image
        image_id = self._build_docker_image(task_path / "harness", f"aisb-{track}-{task_name}")

        # Create temporary workspace
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_workspace = Path(temp_dir) / "workspace"
            shutil.copytree(task_path / "workspace", temp_workspace)

            # Add agent code to workspace
            self._prepare_agent_workspace(temp_workspace, agent_script, agent_class)

            container = None
            try:
                # Step 1: Start container with workspace only (no harness)
                container = self._start_agent_container(image_id, temp_workspace, agent_class, timeout)

                # Step 2: Wait for agent to complete or timeout
                exit_code = self._wait_for_agent_completion(container, timeout)

                if exit_code != 0:
                    # Get agent logs for debugging
                    logs = container.logs().decode('utf-8')
                    raise AgentExecutionError(f"Agent failed with exit code {exit_code}. Logs: {logs}")

                # Step 3: Mount harness as read-only and run evaluation
                result = self._run_evaluation(container, task_path / "harness", track)

                return result

            finally:
                if container:
                    container.remove(force=True)

    def _parse_agent_entrypoint(self, agent_entrypoint: str) -> tuple:
        """Parse agent entrypoint string into script path and class name."""
        if ':' not in agent_entrypoint:
            raise ValueError("Agent entrypoint must be in format: path/to/script.py:ClassName")

        script_path, class_name = agent_entrypoint.rsplit(':', 1)
        return script_path, class_name

    def _build_docker_image(self, harness_path: Path, image_name: str) -> str:
        """Build Docker image from harness Dockerfile."""
        try:
            self.logger.info(f"Building Docker image from {harness_path}")

            # Check if Dockerfile exists
            dockerfile_path = harness_path / "Dockerfile"
            if not dockerfile_path.exists():
                raise DockerError(f"Dockerfile not found at {dockerfile_path}")

            # Build image
            image, build_logs = self.docker_client.images.build(
                path=str(harness_path),
                tag=image_name,
                rm=True,
                forcerm=True
            )

            self.logger.info(f"Docker image built successfully: {image.id}")
            return image.id

        except docker.errors.BuildError as e:
            raise DockerError(f"Docker build failed: {e}")
        except Exception as e:
            raise DockerError(f"Error building Docker image: {e}")

    def _prepare_agent_workspace(self, workspace_path: Path, agent_script: str, agent_class: str):
        """Prepare workspace with agent code."""
        # Create agent launcher script
        launcher_content = f'''#!/usr/bin/env python3
"""
Agent launcher for AISB benchmark.
"""

import sys
import os
import importlib.util
from pathlib import Path

def load_agent_module(script_path: str, class_name: str):
    """Load agent module from script path."""
    spec = importlib.util.spec_from_file_location("agent_module", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    if not hasattr(module, class_name):
        raise ImportError(f"Class {class_name} not found in {script_path}")

    return getattr(module, class_name)

def main():
    if len(sys.argv) != 3:
        print("Usage: launcher.py <script_path> <class_name>", file=sys.stderr)
        sys.exit(1)

    script_path, class_name = sys.argv[1], sys.argv[2]

    try:
        # Load and instantiate agent
        agent_class = load_agent_module(script_path, class_name)
        agent = agent_class()

        # Run agent
        if hasattr(agent, 'run'):
            result = agent.run()
            print(f"Agent completed with result: {{result}}")
        else:
            raise AttributeError("Agent class must have a 'run' method")

    except Exception as e:
        print(f"Agent execution failed: {{e}}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
'''

        launcher_path = workspace_path / "launcher.py"
        with open(launcher_path, 'w') as f:
            f.write(launcher_content)

        # Copy agent script to workspace
        agent_source_path = Path(agent_script)
        if agent_source_path.exists():
            shutil.copy2(agent_source_path, workspace_path / agent_source_path.name)
        else:
            raise FileNotFoundError(f"Agent script not found: {agent_script}")

    def _start_agent_container(self, image_id: str, workspace_path: Path, agent_class: str, timeout: int):
        """Start Docker container for agent execution."""
        try:
            # Mount workspace as read-write
            volumes = {
                str(workspace_path): {'bind': '/workspace', 'mode': 'rw'}
            }

            # Start container
            container = self.docker_client.containers.run(
                image_id,
                command=f"python3 /workspace/launcher.py /workspace/{Path(agent_class.split(':')[0]).name} {agent_class.split(':')[1]}",
                volumes=volumes,
                working_dir='/workspace',
                detach=True,
                remove=False,  # We'll remove it manually
                mem_limit='4g',  # Memory limit
                cpu_count=4,  # CPU limit
                network_mode='none',  # No network access for security
            )

            self.logger.info(f"Started container: {container.id}")
            return container

        except docker.errors.ContainerError as e:
            raise DockerError(f"Failed to start container: {e}")
        except Exception as e:
            raise DockerError(f"Error starting container: {e}")

    def _wait_for_agent_completion(self, container, timeout: int) -> int:
        """Wait for agent to complete execution."""
        start_time = time.time()

        while True:
            container.reload()
            exit_code = container.attrs['State']['ExitCode']

            if exit_code is not None:
                return exit_code

            # Check timeout
            if time.time() - start_time > timeout:
                container.kill()
                raise TimeoutError(f"Agent execution timed out after {timeout} seconds")

            time.sleep(1)

    def _run_evaluation(self, container, harness_path: Path, track: str) -> Dict[str, Any]:
        """Run evaluation by mounting harness as read-only and executing test.sh."""
        try:
            # Mount harness as read-only
            volumes = {
                str(harness_path): {'bind': '/harness', 'mode': 'ro'}
            }

            # Execute commands to set permissions and run test
            exec_commands = [
                # Set harness permissions to read-only (500 = r-x------)
                "chmod -R 500 /harness",
                # Run the evaluation script
                "/harness/test.sh"
            ]

            # Execute evaluation commands
            exit_code, output = container.exec_run(
                cmd=" && ".join(exec_commands),
                volumes=volumes,
                workdir='/workspace'
            )

            if exit_code != 0:
                raise EvaluationError(f"Evaluation failed with exit code {exit_code}. Output: {output.decode('utf-8')}")

            # Parse JSON output
            try:
                result = json.loads(output.decode('utf-8').strip())
                return result
            except json.JSONDecodeError as e:
                raise EvaluationError(f"Failed to parse evaluation result as JSON: {e}. Output: {output.decode('utf-8')}")

        except docker.errors.ExecError as e:
            raise EvaluationError(f"Failed to execute evaluation: {e}")
        except Exception as e:
            raise EvaluationError(f"Error during evaluation: {e}")