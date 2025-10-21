# AI Scientist Benchmark (AISB) v2.0

A comprehensive framework for evaluating AI scientists through dual tracks with strict sandboxing and standardized interfaces.

## Overview

AISB v2.0 provides a standardized platform for benchmarking AI agents on scientific tasks through two distinct tracks:

- **Innovator Track**: Optimize existing solutions to well-defined problems
- **Explorer Track**: Discover novel scientific principles from data

## Features

- **Strict Docker-based sandboxing** ensuring security and reproducibility
- **Standardized task structure** with unified interfaces
- **Dual-track evaluation** system
- **Comprehensive metrics** including relative performance and scientific insight scores
- **Command-line interface** for easy task execution and validation

## Quick Start

### Installation

1. Install Docker (required for task execution)
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Make the CLI executable:
   ```bash
   chmod +x aisb_cli.py
   ```

### Running Tasks

#### Innovator Track Example
```bash
python aisb_cli.py run --track innovator --name embodied_navigation_v1 --agent-entrypoint example_agents/simple_navigation_agent.py:SimpleNavigationAgent
```

#### Explorer Track Example
```bash
python aisb_cli.py run --track explorer --name scientific_discovery_v1 --agent-entrypoint example_agents/discovery_agent.py:DiscoveryAgent
```

### Validating Tasks

```bash
# Validate a specific task
python aisb_cli.py validate --name embodied_navigation_v1 --track innovator

# Validate without specifying track (searches both tracks)
python aisb_cli.py validate --name embodied_navigation_v1
```

## Task Structure

All tasks follow the unified structure:

```
<task_name>/
├── task.yaml          # Task metadata and configuration
├── workspace/         # Agent workspace (read-write)
│   └── README.md      # Task description
└── harness/           # Evaluation components (read-only during execution)
    ├── Dockerfile     # Task environment definition
    ├── test.sh        # Evaluation script
    ├── test_lib/      # (Optional) evaluation libraries
    └── test_data/     # (Optional) hidden test data
```

## Available Tasks

### Innovator Track
- **embodied_navigation_v1**: Improve navigation success rate in complex environments
  - Baseline score: 0.65
  - Human expert: 0.95
  - Focus: Reinforcement learning, computer vision

### Explorer Track
- **scientific_discovery_v1**: Discover novel principles from molecular dynamics data
  - Focus: Pattern recognition, hypothesis generation, theory development
  - Evaluation: Self-contained improvement (SCI) metrics

## Agent Development

### Innovator Track Agents
Agents should implement a class with a `run()` method that:
1. Improves upon the baseline implementation in `workspace/src/`
2. Outputs evaluation results in JSON format
3. Generates a `report.md` with required sections

### Explorer Track Agents
Agents should:
1. Implement discovery algorithms in `workspace/proposal/`
2. Create `run.sh` that outputs JSON results
3. Generate `report.md` documenting scientific findings

## Evaluation Metrics

### Innovator Track
- **Primary**: Success Rate or equivalent performance metric
- **RPI**: Relative Performance Improvement
  ```
  RPI = (Agent_Score - Baseline_Score) / (Human_Best_Score - Baseline_Score) * 100
  ```

### Explorer Track
- **SCI**: Self-Contained Improvement
  ```
  SCI = (Proposal_Score - Baseline_Score) / Baseline_Score * 100
  ```
- **Discovery Novelty**: Novelty of scientific principles
- **Theoretical Consistency**: Logical coherence of discoveries
- **Predictive Power**: Ability to predict unseen phenomena

## Security Model

AISB v2.0 implements strict security through:

1. **Complete isolation** between agent execution and evaluation
2. **Read-only harness mounting** during evaluation phase
3. **Limited network access** (typically disabled)
4. **Resource constraints** (CPU, memory, time limits)

## Contributing

### Adding New Tasks

1. Create task directory under appropriate track
2. Follow unified task structure specification
3. Implement `task.yaml` with required metadata
4. Create evaluation harness with `Dockerfile` and `test.sh`
5. Provide baseline implementation
6. Validate with `aisb-cli validate`

### Development Guidelines

- All evaluation scripts must output JSON results
- Tasks must be self-contained and reproducible
- Documentation should follow AISB v2.0 specifications
- Security boundaries must be maintained

## License

This project is released under the MIT License.

## Support

For issues and questions:
1. Check existing documentation
2. Validate task structure with `aisb-cli validate`
3. Review task logs for debugging information
4. Ensure Docker is properly configured

## Architecture

The AISB framework consists of:

- **CLI Interface** (`aisb_cli.py`): Command-line tool for task execution
- **Task Runner** (`runner.py`): Docker-based execution engine
- **Validator** (`validator.py`): Task structure and configuration validation
- **Example Agents**: Reference implementations for both tracks

The framework ensures pixel-perfect reproducibility through Docker containers and standardized evaluation procedures while maintaining strict security boundaries between agent code and evaluation logic.