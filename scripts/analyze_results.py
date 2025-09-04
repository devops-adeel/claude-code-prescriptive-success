#!/usr/bin/env python3
"""
Analyze evaluation results to compute compliance scores.
Processes the raw results JSON to generate summary statistics.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

def analyze_results(results_file):
    """Analyze diagnostic results and compute compliance scores."""
    
    with open(results_file) as f:
        data = json.load(f)
    
    # Aggregate scores by evaluator
    evaluator_scores = defaultdict(list)
    
    for result in data.get('results', []):
        for evaluation in result.get('evaluations', []):
            evaluator = evaluation.get('evaluator')
            score = evaluation.get('score', 0)
            evaluator_scores[evaluator].append(score)
    
    # Calculate compliance rates
    compliance_data = {}
    
    for evaluator, scores in evaluator_scores.items():
        if scores:
            avg_score = sum(scores) / len(scores)
            # Compliance rate: how many items passed (score >= 0.5)
            passed = sum(1 for s in scores if s >= 0.5)
            compliance_rate = passed / len(scores)
            
            compliance_data[evaluator] = {
                'average_score': avg_score,
                'compliance_rate': compliance_rate,
                'total_items': len(scores),
                'passed_items': passed
            }
    
    # Calculate overall compliance
    if compliance_data:
        overall_compliance = sum(d['compliance_rate'] for d in compliance_data.values()) / len(compliance_data)
    else:
        overall_compliance = 0
    
    # Create the structure expected by check_compliance.py
    output = {
        'evaluator_scores': compliance_data,
        'overall_compliance': overall_compliance,
        'run_name': data.get('run_name'),
        'timestamp': data.get('timestamp')
    }
    
    return output

if __name__ == '__main__':
    # Get the results file
    if len(sys.argv) > 1:
        results_file = Path(sys.argv[1])
    else:
        results_file = Path('data/results/diagnostic_results_diagnostic_eval_20250904_040323.json')
    
    if not results_file.exists():
        print(f"File not found: {results_file}")
        sys.exit(1)
    
    # Analyze and print results
    results = analyze_results(results_file)
    
    print("\n=== Diagnostic Evaluation Summary ===")
    print(f"Run: {results['run_name']}")
    print(f"Timestamp: {results['timestamp']}")
    print(f"\nOverall Compliance: {results['overall_compliance']:.1%}")
    print("\nEvaluator Scores:")
    print("-" * 50)
    
    for evaluator, data in results['evaluator_scores'].items():
        status = '✓' if data['compliance_rate'] >= 0.7 else '⚠️' if data['compliance_rate'] >= 0.5 else '✗'
        print(f"{status} {evaluator}:")
        print(f"  Compliance Rate: {data['compliance_rate']:.1%} ({data['passed_items']}/{data['total_items']} passed)")
        print(f"  Average Score: {data['average_score']:.2f}")
    
    # Save processed results
    output_file = results_file.parent / f"processed_{results_file.name}"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✓ Processed results saved to: {output_file.name}")