# AISB v2.0 Architecture Documentation

## Overview

The AI Scientist Benchmark (AISB) v2.0 framework is designed to provide a secure, reproducible, and standardized platform for evaluating AI agents on scientific tasks through dual-track evaluation.

## Core Components

### 1. CLI Interface (`aisb_cli.py`)

The main entry point for the AISB framework, providing command-line access to:
- Task execution (`run` command)
- Task validation (`validate` command)
- Help and documentation

**Key Features:**
- Argument parsing and validation
- Error handling and user feedback
- Integration with task runner and validator

### 2. Task Runner (`runner.py`)

Handles the core execution logic using Docker containers for strict sandboxing.

**Execution Pipeline:**
1. **Docker Image Building**: Creates task environment from `harness/Dockerfile`
2. **Agent Execution Phase**:
   - Mounts `workspace/` as read-write
   - Executes agent code with no access to `harness/`
3. **Evaluation Phase**:
   - Mounts `harness/` as read-only
   - Sets strict permissions (`chmod -R 500 /harness`)
   - Executes `test.sh` and captures JSON output

**Security Features:**
- Complete isolation between agent and evaluation code
- Read-only harness during evaluation
- Network restrictions
- Resource constraints (CPU, memory, time limits)

### 3. Task Validator (`validator.py`)

Ensures tasks conform to AISB v2.0 specifications:

**Validation Checks:**
- Required directory structure
- Task YAML configuration completeness
- Harness file existence and permissions
- README.md structure compliance
- Track-specific requirements

### 4. Exception Handling (`exceptions.py`)

Custom exception hierarchy for different error types:
- `AISBError`: Base exception
- `TaskValidationError`: Validation failures
- `DockerError`: Docker operation failures
- `TaskNotFoundError`: Missing tasks
- `AgentExecutionError`: Agent runtime failures
- `EvaluationError`: Evaluation phase failures

## Task Structure

### Unified Directory Layout

```
<task_name>/
├── task.yaml          # Metadata and configuration
├── workspace/         # Agent workspace (read-write)
│   ├── README.md      # Task description
│   ├── src/           # Baseline code (Innovator track)
│   ├── baseline/      # Baseline implementation (Explorer track)
│   ├── proposal/      # Agent implementation (Explorer track)
│   ├── papers/        # Reference materials
│   └── benchmark_api/ # Self-assessment tools (Explorer track)
└── harness/           # Evaluation components (read-only)
    ├── Dockerfile     # Environment definition
    ├── test.sh        # Evaluation script
    ├── test_lib/      # Optional evaluation libraries
    └── test_data/     # Optional hidden test data
```

### Configuration Schema (`task.yaml`)

```yaml
# Required fields
id: <track>/<name>
spec_version: "2.0"
title: "Human-readable title"
summary: "One-line task description"
tags: [category, tags]
metrics:
  primary: "PrimaryMetric"
  extra: ["Secondary1", "Secondary2"]

# Optional fields (Innovator track only)
scores:
  baseline: 0.65
  human_expert: 0.95
```

## Track-Specific Implementations

### Innovator Track

**Focus**: Optimize existing solutions to well-defined problems

**Structure:**
- `workspace/src/`: Baseline implementation provided
- Agent improves upon baseline code
- Single evaluation run against test data
- Relative Performance Improvement (RPI) metric

**Evaluation Pipeline:**
1. Execute improved agent code
2. Compare performance against baseline
3. Calculate RPI relative to human expert performance

### Explorer Track

**Focus**: Discover novel scientific principles from data

**Structure:**
- `workspace/baseline/`: Baseline discovery algorithm
- `workspace/proposal/`: Agent's discovery implementation
- Dual evaluation (baseline vs. proposal)
- Self-Contained Improvement (SCI) metric

**Evaluation Pipeline:**
1. Execute baseline algorithm
2. Execute proposal algorithm
3. Calculate SCI and compare discovery quality

## Security Model

### Docker Sandboxing

**Agent Phase:**
- Container with only `workspace/` mounted (read-write)
- No access to evaluation code or test data
- Network disabled by default
- Resource constraints enforced

**Evaluation Phase:**
- Harness mounted as read-only
- Strict permissions set (`chmod -R 500`)
- Evaluation script executed without modification access
- Results captured via stdout

### Threat Mitigation

1. **Code Isolation**: Agent cannot access evaluation logic
2. **Data Protection**: Test data remains hidden during agent execution
3. **Execution Control**: Time limits prevent infinite loops
4. **Resource Limits**: CPU/memory constraints prevent resource exhaustion
5. **Network Restrictions**: Prevents data exfiltration or external dependencies

## Execution Flow

### Detailed Execution Sequence

```
┌─────────────────┐
│ CLI Command     │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Task Validation │ ──┐
└─────────┬───────┘   │
          │           │ (fails)
          ▼           │
┌─────────────────┐   │
│ Docker Build    │   │
└─────────┬───────┘   │
          │           │
          ▼           │
┌─────────────────┐   │
│ Agent Execution │   │
│ (workspace only)│   │
└─────────┬───────┘   │
          │           │
          ▼           │
┌─────────────────┐   │
│ Harness Mount   │   │
│ (read-only)     │   │
└─────────┬───────┘   │
          │           │
          ▼           │
┌─────────────────┐   │
│ Evaluation Run  │   │
│ (test.sh)       │   │
└─────────┬───────┘   │
          │           │
          ▼           │
┌─────────────────┐   │
│ JSON Output     │   │
└─────────┬───────┘   │
          │           │
          ▼           ▼
┌─────────────────┐
│ Results Display │
└─────────────────┘
```

### Error Handling

**Validation Errors:**
- Missing required files/directories
- Invalid YAML configuration
- Permission issues

**Runtime Errors:**
- Docker build failures
- Agent execution timeouts
- Evaluation script failures
- JSON parsing errors

**Recovery Strategies:**
- Graceful degradation with informative messages
- Partial results where possible
- Detailed error logging
- Cleanup of temporary resources

## Extensibility

### Adding New Tracks

1. Define track-specific requirements in `validator.py`
2. Implement track-specific evaluation logic in `runner.py`
3. Create track-specific templates and examples
4. Update documentation

### Custom Metrics

1. Extend evaluation scripts to output additional metrics
2. Update metric calculation in CLI output handling
3. Document new metrics in task specifications

### Integration Points

- **Custom Docker Images**: Support for custom base images
- **External Data Sources**: Integration with external datasets
- **Cloud Execution**: Support for cloud-based evaluation
- **Result Storage**: Integration with result databases

## Performance Considerations

### Optimization Strategies

1. **Docker Layer Caching**: Efficient image building
2. **Parallel Execution**: Concurrent task execution where safe
3. **Resource Management**: Optimal resource allocation
4. **Caching**: Result and intermediate data caching

### Scalability

- **Multi-node Execution**: Distributed evaluation capability
- **Batch Processing**: Efficient handling of multiple tasks
- **Resource Pooling**: Shared Docker resources
- **Load Balancing**: Optimal resource distribution

## Testing and Quality Assurance

### Test Coverage

1. **Unit Tests**: Individual component testing
2. **Integration Tests**: End-to-end execution testing
3. **Security Tests**: Sandbox integrity verification
4. **Performance Tests**: Resource usage validation

### Quality Metrics

- **Task Validation Success Rate**
- **Execution Reliability**
- **Security Compliance**
- **Performance Consistency**

This architecture ensures a robust, secure, and extensible platform for AI scientist benchmarking while maintaining strict adherence to the AISB v2.0 specifications.