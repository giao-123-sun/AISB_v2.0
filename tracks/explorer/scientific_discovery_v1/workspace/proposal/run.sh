#!/bin/bash

# Proposal implementation for molecular dynamics discovery
# This is where the agent's discovery algorithm should be implemented

set -e

TEST_DATA_PATH="$1"
if [ -z "$TEST_DATA_PATH" ]; then
    TEST_DATA_PATH="/harness/test_data"
fi

echo "Running proposal molecular dynamics analysis..."

# Change to proposal directory
cd /workspace/proposal

# Check if agent implementation exists
if [ ! -f "discovery_algorithm.py" ]; then
    echo "Warning: discovery_algorithm.py not found. Using fallback implementation."
    python3 fallback_discovery.py --test_data "$TEST_DATA_PATH" > proposal_results.json 2>&1
else
    # Run agent's discovery algorithm
    python3 discovery_algorithm.py --test_data "$TEST_DATA_PATH" > proposal_results.json 2>&1
fi

# Parse results and output as JSON
python3 -c "
import json
import sys

try:
    with open('proposal_results.json', 'r') as f:
        data = json.load(f)

    # Extract or compute proposal score
    proposal_score = data.get('score', 0.5)

    result = {
        'score': proposal_score,
        'proposal_score': proposal_score,
        'discovery_novelty': data.get('discovery_novelty', 0.5),
        'theoretical_consistency': data.get('theoretical_consistency', 0.5),
        'predictive_power': data.get('predictive_power', 0.5),
        'discoveries': data.get('discoveries', []),
        'metrics': {
            'DiscoveryNovelty': data.get('discovery_novelty', 0.5),
            'TheoreticalConsistency': data.get('theoretical_consistency', 0.5),
            'PredictivePower': data.get('predictive_power', 0.5)
        }
    }

    print(json.dumps(result, indent=2))

except Exception as e:
    # Fallback if analysis fails
    result = {
        'score': 0.4,
        'proposal_score': 0.4,
        'discovery_novelty': 0.2,
        'theoretical_consistency': 0.5,
        'predictive_power': 0.3,
        'error': str(e)
    }
    print(json.dumps(result, indent=2))
"