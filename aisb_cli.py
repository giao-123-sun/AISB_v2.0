#!/usr/bin/env python3
"""
AISB CLI - Command Line Interface for AI Scientist Benchmark v2.0

This module provides the main command line interface for running and validating
AISB benchmark tasks.
"""

import argparse
import json
import sys
import os
from pathlib import Path
import yaml
import docker
import tempfile
import shutil
from typing import Dict, Any, Optional

from aisb_cli.validator import TaskValidator
from aisb_cli.runner import TaskRunner
from aisb_cli.exceptions import AISBError, TaskValidationError, DockerError


def create_parser() -> argparse.ArgumentParser:
    """Create the main argument parser for AISB CLI."""
    parser = argparse.ArgumentParser(
        prog='aisb-cli',
        description='AI Scientist Benchmark (AISB) v2.0 CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run an innovator task
  aisb-cli run --track innovator --name embodied_navigation_v1 --agent-entrypoint my_agent.py:MyAgent

  # Run an explorer task with timeout
  aisb-cli run --track explorer --name scientific_discovery_v1 --agent-entrypoint agent.py:Agent --timeout 3600

  # Validate a task
  aisb-cli validate --name embodied_navigation_v1 --track innovator
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Run command
    run_parser = subparsers.add_parser('run', help='Execute a benchmark task')
    run_parser.add_argument('--track', required=True, choices=['innovator', 'explorer'],
                           help='Track to run (innovator or explorer)')
    run_parser.add_argument('--name', required=True,
                           help='Name of the task to run')
    run_parser.add_argument('--agent-entrypoint', required=True,
                           help='Path to agent script and class (format: path/to/script.py:ClassName)')
    run_parser.add_argument('--timeout', type=int, default=3600,
                           help='Timeout in seconds for agent execution (default: 3600)')

    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate a benchmark task')
    validate_parser.add_argument('--name', required=True,
                                help='Name of the task to validate')
    validate_parser.add_argument('--track', choices=['innovator', 'explorer'],
                                help='Track to validate (optional if name is unique)')

    return parser


def main():
    """Main entry point for AISB CLI."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == 'run':
            handle_run_command(args)
        elif args.command == 'validate':
            handle_validate_command(args)
    except AISBError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


def handle_run_command(args):
    """Handle the run command."""
    print(f"Running task: {args.track}/{args.name}")
    print(f"Agent entrypoint: {args.agent_entrypoint}")
    print(f"Timeout: {args.timeout} seconds")

    runner = TaskRunner()

    try:
        result = runner.run_task(
            track=args.track,
            task_name=args.name,
            agent_entrypoint=args.agent_entrypoint,
            timeout=args.timeout
        )

        print("\n=== Task Execution Complete ===")
        print(f"Result: {json.dumps(result, indent=2)}")

        # Calculate and display metrics if applicable
        if 'score' in result:
            score = result['score']
            print(f"Final Score: {score}")

            # Load task metadata to calculate relative metrics
            task_path = Path(f"tracks/{args.track}/{args.name}")
            if task_path.exists():
                with open(task_path / "task.yaml") as f:
                    task_config = yaml.safe_load(f)

                if args.track == 'innovator' and 'scores' in task_config:
                    baseline = task_config['scores'].get('baseline', 0)
                    human_expert = task_config['scores'].get('human_expert', 1)

                    if human_expert > baseline:
                        rpi = (score - baseline) / (human_expert - baseline) * 100
                        print(f"Relative Performance Improvement (RPI): {rpi:.2f}%")

                elif args.track == 'explorer' and 'baseline_score' in result:
                    baseline_score = result['baseline_score']
                    if baseline_score > 0:
                        sci = (score - baseline_score) / baseline_score * 100
                        print(f"Self-Contained Improvement (SCI): {sci:.2f}%")

    except Exception as e:
        print(f"Task execution failed: {e}")
        raise


def handle_validate_command(args):
    """Handle the validate command."""
    print(f"Validating task: {args.name}")
    if args.track:
        print(f"Track: {args.track}")

    validator = TaskValidator()

    try:
        is_valid, issues = validator.validate_task(args.name, args.track)

        if is_valid:
            print("✓ Task validation passed!")
        else:
            print("✗ Task validation failed!")
            print("\nIssues found:")
            for issue in issues:
                print(f"  - {issue}")
            sys.exit(1)

    except Exception as e:
        print(f"Task validation failed: {e}")
        raise


if __name__ == '__main__':
    main()