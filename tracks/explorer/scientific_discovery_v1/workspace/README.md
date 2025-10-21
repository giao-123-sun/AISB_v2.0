# Novel Scientific Discovery in Molecular Dynamics

## Goal
Your goal is to discover novel scientific principles governing molecular dynamics from simulation data. You must develop new theories, models, or principles that explain observed phenomena without relying on existing established theories in the field.

## Background
Molecular dynamics simulations generate vast amounts of data about how molecules interact, move, and evolve over time. While many established theories exist (statistical mechanics, thermodynamics, quantum mechanics), there may still be undiscovered principles that govern complex molecular behaviors.

The challenge is to analyze raw molecular dynamics simulation data and extract new scientific insights. This requires:
- Pattern recognition in high-dimensional time series data
- Hypothesis generation and testing
- Mathematical modeling of discovered principles
- Validation against both simulation and experimental data

Unlike traditional machine learning tasks that focus on prediction accuracy, this task evaluates your ability to generate novel, scientifically meaningful discoveries.

## Provided Files
- `papers/`: Collection of reference papers for background knowledge (use for inspiration, not direct application)
- `benchmark_api/`: Self-assessment tools to evaluate your discoveries
- `data/`: Raw molecular dynamics simulation data (accessible through benchmark API)
- `baseline/`: Baseline implementation for comparison
- `proposal/`: Directory where your discovery implementation should be placed

## Your Mission
1. **Exploration Phase**: Analyze the provided molecular dynamics simulation data to identify patterns and anomalies
2. **Hypothesis Generation**: Formulate novel hypotheses about underlying principles
3. **Model Development**: Create mathematical models or algorithms that embody your discoveries
4. **Validation**: Test your hypotheses against unseen data and evaluate their predictive power
5. **Theory Formulation**: Articulate your discoveries as coherent scientific principles

Your implementation should be placed in `workspace/proposal/` and include:
- `run.sh`: Execution script that outputs performance metrics as JSON
- Supporting code files for your discovery algorithm
- A `report.md` documenting your scientific findings

## Evaluation
Your discoveries will be evaluated based on:

1. **Self-Contained Improvement (SCI)**: Performance improvement over baseline
   - SCI = (Proposal_Score - Baseline_Score) / Baseline_Score * 100

2. **Discovery Novelty**: How new and unexpected your discoveries are
3. **Theoretical Consistency**: Logical coherence of your proposed principles
4. **Predictive Power**: Ability to predict unseen molecular behaviors

The evaluation will compare your `proposal/run.sh` performance against `baseline/run.sh` on held-out test data.

**Important**: You should not rely on existing molecular dynamics theories. Instead, focus on data-driven discovery of novel principles.