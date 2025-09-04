#!/usr/bin/env python3
"""
Enhanced evaluation script with structured metadata in comments
This version properly adds metadata to Langfuse scores within API constraints
"""

import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def create_structured_score_comment(diagnostic_result, evaluator_name, score):
    """
    Create a structured comment that includes both metadata and diagnostic details
    This works within Langfuse's constraints (comment field only)
    """
    
    # Count issues by severity
    high_severity = 0
    medium_severity = 0
    low_severity = 0
    
    for key in ['issues_found', 'convention_violations', 'framework_issues', 
                'error_handling_gaps', 'testing_observations']:
        if key in diagnostic_result:
            for issue in diagnostic_result[key]:
                severity = issue.get('severity', issue.get('impact', 'MEDIUM'))
                if severity == 'HIGH':
                    high_severity += 1
                elif severity == 'MEDIUM':
                    medium_severity += 1
                else:
                    low_severity += 1
    
    # Create structured metadata that fits in comment field
    metadata = {
        "metadata": {
            "score_category": get_score_category(score),
            "compliance_area": get_compliance_area(evaluator_name),
            "issue_summary": {
                "high": high_severity,
                "medium": medium_severity,
                "low": low_severity,
                "total": high_severity + medium_severity + low_severity
            },
            "implementation_complexity": diagnostic_result.get('implementation_complexity', 'MEDIUM'),
            "timestamp": datetime.now().isoformat()
        },
        "diagnostic": {
            # Include key parts of diagnostic
            "root_cause": diagnostic_result.get('root_cause', 'Not specified')[:200],
            "suggested_approach": diagnostic_result.get('suggested_approach', 'Not specified')[:200],
            "top_issues": []
        }
    }
    
    # Add top 3 issues
    for key in ['issues_found', 'convention_violations', 'framework_issues', 
                'error_handling_gaps', 'testing_observations']:
        if key in diagnostic_result:
            for issue in diagnostic_result[key][:3]:  # Top 3 only
                metadata['diagnostic']['top_issues'].append({
                    'type': issue.get('type', 'unknown'),
                    'severity': issue.get('severity', issue.get('impact', 'MEDIUM')),
                    'description': issue.get('description', '')[:100]
                })
    
    # Convert to JSON string - this is what goes in the comment field
    return json.dumps(metadata, indent=2)[:2000]  # Langfuse may have comment length limits

def get_score_category(score):
    """Categorize score into performance bands"""
    if score >= 0.8:
        return "excellent"
    elif score >= 0.6:
        return "good"
    elif score >= 0.4:
        return "needs_improvement"
    elif score >= 0.2:
        return "poor"
    else:
        return "critical"

def get_compliance_area(evaluator_name):
    """Map evaluator to compliance area"""
    mapping = {
        'library_verification_diagnostic': 'dependency_management',
        'convention_detection_diagnostic': 'code_style',
        'framework_pattern_diagnostic': 'architectural_patterns',
        'error_handling_diagnostic': 'reliability',
        'testing_practice_diagnostic': 'test_infrastructure'
    }
    return mapping.get(evaluator_name, 'general')

def enhanced_score_trace(root_span, evaluator_name, score, diagnostic_result):
    """
    Enhanced version of score_trace that includes structured metadata
    This is what we should use in future evaluations
    """
    
    # Create structured comment with metadata
    structured_comment = create_structured_score_comment(
        diagnostic_result, 
        evaluator_name, 
        score
    )
    
    # Send to Langfuse with metadata in comment
    root_span.score_trace(
        name=evaluator_name,
        value=score,
        comment=structured_comment
    )
    
    logger.info(f"Score sent with structured metadata: {evaluator_name} = {score}")
    
    return structured_comment

# Example of how to update run_remote_evaluation.py
def get_updated_evaluation_code():
    """Returns the code changes needed for run_remote_evaluation.py"""
    
    return """
# In run_remote_evaluation.py, replace lines 186-194 with:

# Calculate numeric score
score = self.calculate_diagnostic_score(eval_result['result'])

# Create structured metadata comment
metadata = {
    "metadata": {
        "score_category": "excellent" if score >= 0.8 else "good" if score >= 0.6 else "needs_improvement" if score >= 0.4 else "poor" if score >= 0.2 else "critical",
        "compliance_area": evaluator['name'].replace('_diagnostic', ''),
        "issue_count": len(eval_result['result'].get('issues_found', [])) + len(eval_result['result'].get('convention_violations', [])),
        "complexity": eval_result['result'].get('implementation_complexity', 'MEDIUM')
    },
    "diagnostic_summary": {
        "root_cause": eval_result['result'].get('root_cause', '')[:200],
        "approach": eval_result['result'].get('suggested_approach', '')[:200]
    }
}

# Add score to trace with structured metadata
root_span.score_trace(
    name=evaluator['name'],
    value=score,
    comment=json.dumps(metadata, indent=2)[:2000]  # Structured metadata in comment
)
"""

def main():
    """Explain the metadata situation"""
    
    print("\n=== LANGFUSE METADATA REALITY CHECK ===\n")
    
    print("CURRENT STATE:")
    print("✅ Scores ARE in Langfuse with diagnostic JSON in comments")
    print("✅ The diagnostic data includes all issues, root causes, and suggestions")
    print("❌ There's no separate 'metadata' field in Langfuse's score API")
    print("❌ Existing scores cannot be retroactively updated\n")
    
    print("WHAT'S ACTUALLY IN LANGFUSE NOW:")
    print("- Score name: evaluator_name")
    print("- Score value: 0.0 to 1.0")
    print("- Comment: Full diagnostic JSON (truncated to 1000 chars)")
    print("  This includes: issues_found, root_cause, suggested_approach, etc.\n")
    
    print("FOR FUTURE EVALUATIONS:")
    print("We can structure the comment field better with:")
    print("1. A 'metadata' section with score categories and summaries")
    print("2. A 'diagnostic' section with key findings")
    print("3. Both sections in a single JSON structure\n")
    
    print("VIEWING THE DATA:")
    print("In Langfuse UI (http://langfuse.local):")
    print("1. Go to Datasets → claude-code-baseline-prescriptive")
    print("2. Click on the latest run (diagnostic_eval_20250904_040323)")
    print("3. Each item shows 5 scores with diagnostic JSON in comments")
    print("4. The comments contain all the diagnostic details\n")
    
    print("BOTTOM LINE:")
    print("✅ All diagnostic data IS in Langfuse (in comment field)")
    print("✅ Future runs can use better structured comments")
    print("❌ Cannot add separate metadata fields (API limitation)")
    print("❌ Cannot update existing scores retroactively")

if __name__ == '__main__':
    main()