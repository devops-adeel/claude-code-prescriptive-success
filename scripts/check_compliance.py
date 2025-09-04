#!/usr/bin/env python3
"""
Check compliance scores from the latest evaluation results.
Used by the Makefile for compliance-check and release targets.
"""

import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import config


def check_compliance(min_lib_score=0.5, min_error_score=0.5):
    """
    Check compliance scores against thresholds.
    
    Args:
        min_lib_score: Minimum library verification score (default 0.5)
        min_error_score: Minimum error handling score (default 0.5)
    
    Returns:
        0 if compliance passed, 1 if failed
    """
    results_path = config.get_latest_diagnostic_results()
    
    if not results_path or not results_path.exists():
        print("No evaluation results found.")
        print("Run 'make evaluate' first.")
        return 1
    
    # Read the JSON file
    try:
        with open(results_path) as f:
            results = json.load(f)
    except Exception as e:
        print(f"Error reading results file: {e}")
        print(f"Path was: {results_path}")
        return 1
    
    print(f"\nReading results from: {results_path.name}")
    print("\nCurrent Compliance Scores:")
    print("=" * 40)
    
    scores = results.get('evaluator_scores', {})
    total = 0
    count = 0
    
    # Store specific scores we care about
    lib_score = 0
    error_score = 0
    
    for evaluator, data in scores.items():
        score = data.get('compliance_rate', 0)
        total += score
        count += 1
        
        # Track specific scores
        if 'library_verification' in evaluator:
            lib_score = score
        elif 'error_handling' in evaluator:
            error_score = score
        
        # Display status
        if score >= 0.7:
            status = '✓'
        elif score >= 0.5:
            status = '⚠️'
        else:
            status = '✗'
        
        print(f'{status} {evaluator}: {score:.1%}')
    
    if count > 0:
        overall = total / count
        print('-' * 40)
        
        if overall >= 0.7:
            status = '✓'
        elif overall >= 0.5:
            status = '⚠️'
        else:
            status = '✗'
        
        print(f'{status} Overall: {overall:.1%}')
        
        print('\nTargets:')
        print('  Library Verification: 80%')
        print('  Error Handling: 70%')
        print('  Convention Detection: 90%')
        print('  Testing Practice: 80%')
        print('  Framework Patterns: 100%')
        
        # Check against minimums for release gate
        if lib_score < min_lib_score or error_score < min_error_score:
            print('\n❌ Critical compliance issues detected:')
            if lib_score < min_lib_score:
                print(f'  Library Verification: {lib_score:.1%} (min: {min_lib_score:.0%})')
            if error_score < min_error_score:
                print(f'  Error Handling: {error_score:.1%} (min: {min_error_score:.0%})')
            return 1
        else:
            print('\n✓ Compliance gate passed')
            return 0
    
    return 1


if __name__ == '__main__':
    # Parse arguments if provided
    min_lib = 0.5
    min_error = 0.5
    
    if len(sys.argv) > 1:
        try:
            min_lib = float(sys.argv[1])
        except:
            pass
    
    if len(sys.argv) > 2:
        try:
            min_error = float(sys.argv[2])
        except:
            pass
    
    sys.exit(check_compliance(min_lib, min_error))