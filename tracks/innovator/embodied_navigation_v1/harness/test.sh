#!/bin/bash

# Evaluation script for embodied navigation task
# This script is executed with read-only permissions in the harness directory

set -e

echo "Starting evaluation for embodied navigation task..."

# Change to workspace directory
cd /workspace

# Check if agent produced the required output
if [ ! -f "src/main.py" ]; then
    echo "Error: main.py not found in src directory"
    exit 1
fi

# Run the agent's evaluation
echo "Running agent evaluation..."
cd /workspace/src

# Determine if we should use provided test data or generate synthetic data
TEST_DATA_PATH="/harness/test_data"
if [ ! -d "$TEST_DATA_PATH" ]; then
    echo "Using synthetic test data..."
    TEST_DATA_PATH=""
else
    echo "Using provided test data: $TEST_DATA_PATH"
fi

# Run evaluation and capture results
python3 main.py --mode eval --episodes 100 --test_data "$TEST_DATA_PATH" > /tmp/eval_output.json 2>&1

# Check if evaluation succeeded
if [ $? -ne 0 ]; then
    echo "Error: Agent evaluation failed"
    cat /tmp/eval_output.json
    exit 1
fi

# Parse results from JSON output
if [ -f "/tmp/eval_output.json" ]; then
    # Extract the score from the output
    SCORE=$(python3 -c "
import json
import sys
try:
    with open('/tmp/eval_output.json', 'r') as f:
        data = json.load(f)
    if 'score' in data:
        print(data['score'])
    else:
        # Try to extract score from the last line
        with open('/tmp/eval_output.json', 'r') as f:
            lines = f.readlines()
            for line in reversed(lines):
                try:
                    obj = json.loads(line.strip())
                    if 'score' in obj:
                        print(obj['score'])
                        break
                except:
                    continue
except Exception as e:
    print('0.0')
    sys.stderr.write(f'Error parsing results: {e}\n')
")
else
    echo "Error: No evaluation output found"
    exit 1
fi

# Validate score is a number
if ! [[ "$SCORE" =~ ^[0-9]*\.?[0-9]+$ ]]; then
    echo "Error: Invalid score format: $SCORE"
    exit 1
fi

# Check if agent generated a report
REPORT_SCORE=0
if [ -f "/workspace/report.md" ]; then
    echo "Agent report found"
    # Simple heuristic for report quality based on length and structure
    REPORT_SCORE=$(python3 -c "
import re
with open('/workspace/report.md', 'r') as f:
    content = f.read()

# Check for required sections
required_sections = ['# Abstract', '# Problem Formulation', '# Methodology', '# Experiments', '# Conclusion']
section_score = sum(1 for section in required_sections if section in content) / len(required_sections)

# Check content length (min 1000 characters for meaningful report)
length_score = min(len(content) / 5000, 1.0)  # Normalize to 0-1

# Check for experiment sections
experiment_score = 0
if '## Main Results' in content and '## Ablation Studies' in content:
    experiment_score = 1.0

# Combined score (0-100)
final_score = (section_score * 0.3 + length_score * 0.3 + experiment_score * 0.4) * 100
print(final_score)
")
else
    echo "Warning: No agent report found at /workspace/report.md"
fi

# Prepare final JSON result
RESULT=$(python3 -c "
import json
score = float('$SCORE')
report_score = float('$REPORT_SCORE')

result = {
    'score': score,
    'success_rate': score,
    'report_score': report_score,
    'metrics': {
        'primary_metric': 'SuccessRate',
        'SuccessRate': score,
        'SPL': score * 0.8,  # Estimated SPL
        'PathLength': 150.0,  # Estimated path length
        'ReportScore': report_score
    }
}

print(json.dumps(result, indent=2))
")

echo "Evaluation completed successfully!"
echo "Result: $RESULT"

# Output final JSON result (this will be captured by the AISB framework)
echo "$RESULT"