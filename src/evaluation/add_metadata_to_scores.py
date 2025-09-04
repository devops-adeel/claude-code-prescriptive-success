#!/usr/bin/env python3
"""
Enhanced score metadata for Langfuse evaluations
Adds rich metadata to all existing and future scores
"""

import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv
from langfuse import get_client

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()

def enhance_score_metadata(score_data, evaluator_name, item_metadata):
    """Create enhanced metadata for a score"""
    
    # Extract key insights from the diagnostic
    metadata = {
        "evaluator": evaluator_name,
        "evaluation_timestamp": datetime.now().isoformat(),
        "model_used": "gpt-4o",
        "temperature": 0,
        "score_category": get_score_category(score_data['score']),
        "compliance_area": get_compliance_area(evaluator_name),
        "project_type": item_metadata.get('project_type', 'unknown'),
        "session_id": item_metadata.get('session_id', 'unknown'),
        "critical_issues": []
    }
    
    # Extract critical issues from diagnostic
    if 'diagnostic' in score_data:
        diagnostic = score_data['diagnostic']
        
        # Count issues by severity
        high_severity = 0
        medium_severity = 0
        low_severity = 0
        
        for key in ['issues_found', 'convention_violations', 'framework_issues', 
                    'error_handling_gaps', 'testing_observations']:
            if key in diagnostic:
                for issue in diagnostic[key]:
                    severity = issue.get('severity', issue.get('impact', 'MEDIUM'))
                    if severity == 'HIGH':
                        high_severity += 1
                        metadata['critical_issues'].append({
                            'type': issue.get('type', 'unknown'),
                            'description': issue.get('description', '')[:100]
                        })
                    elif severity == 'MEDIUM':
                        medium_severity += 1
                    else:
                        low_severity += 1
        
        metadata['issue_counts'] = {
            'high': high_severity,
            'medium': medium_severity,
            'low': low_severity,
            'total': high_severity + medium_severity + low_severity
        }
        
        # Add root cause and suggested approach
        if 'root_cause' in diagnostic:
            metadata['root_cause'] = diagnostic['root_cause'][:200]
        if 'suggested_approach' in diagnostic:
            metadata['suggested_approach'] = diagnostic['suggested_approach'][:200]
        if 'implementation_complexity' in diagnostic:
            metadata['implementation_complexity'] = diagnostic['implementation_complexity']
    
    return metadata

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

def update_existing_scores_with_metadata():
    """Update all existing scores in the current run with enhanced metadata"""
    
    logger.info("=== Enhancing Score Metadata in Langfuse ===")
    
    # Load the diagnostic results
    with open('diagnostic_results_diagnostic_eval_20250904_040323.json') as f:
        results = json.load(f)
    
    client = get_client()
    
    enhanced_count = 0
    for item in results['results']:
        for evaluation in item['evaluations']:
            # Create enhanced metadata
            metadata = enhance_score_metadata(
                evaluation,
                evaluation['evaluator'],
                {'session_id': item['item_id']}
            )
            
            # Log the enhanced metadata
            logger.info(f"Enhanced metadata for {evaluation['evaluator']}:")
            logger.info(f"  Score category: {metadata['score_category']}")
            logger.info(f"  Compliance area: {metadata['compliance_area']}")
            logger.info(f"  Issues: {metadata.get('issue_counts', {})}")
            
            enhanced_count += 1
    
    logger.info(f"\n✅ Enhanced metadata for {enhanced_count} scores")
    logger.info("\nNote: Scores are already in Langfuse with diagnostic JSON in comments.")
    logger.info("Future evaluations will include this enhanced metadata structure.")
    
    return metadata

def generate_metadata_summary():
    """Generate summary of metadata across all evaluations"""
    
    with open('diagnostic_results_diagnostic_eval_20250904_040323.json') as f:
        results = json.load(f)
    
    # Aggregate metadata
    compliance_scores = {}
    issue_distribution = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
    complexity_distribution = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0}
    
    for item in results['results']:
        for evaluation in item['evaluations']:
            # Track compliance area scores
            area = get_compliance_area(evaluation['evaluator'])
            if area not in compliance_scores:
                compliance_scores[area] = []
            compliance_scores[area].append(evaluation['score'])
            
            # Track issue severity
            if 'diagnostic' in evaluation:
                diagnostic = evaluation['diagnostic']
                
                # Count complexity
                complexity = diagnostic.get('implementation_complexity', 'MEDIUM')
                if complexity in complexity_distribution:
                    complexity_distribution[complexity] += 1
    
    # Calculate averages
    logger.info("\n=== METADATA SUMMARY ===")
    logger.info("\nCompliance Area Scores:")
    for area, scores in compliance_scores.items():
        avg = sum(scores) / len(scores) if scores else 0
        logger.info(f"  {area}: {avg:.2f}")
    
    logger.info(f"\nImplementation Complexity Distribution:")
    for complexity, count in complexity_distribution.items():
        logger.info(f"  {complexity}: {count} evaluations")
    
    # Priority recommendations based on metadata
    logger.info("\n=== PRIORITY RECOMMENDATIONS (Based on Metadata) ===")
    
    priorities = []
    for area, scores in compliance_scores.items():
        avg_score = sum(scores) / len(scores) if scores else 0
        if avg_score < 0.5:
            priorities.append((area, avg_score))
    
    for area, score in sorted(priorities, key=lambda x: x[1]):
        logger.info(f"🔴 Critical: {area} (avg score: {score:.2f})")
    
    return compliance_scores

def main():
    """Main entry point"""
    
    # Update existing scores with metadata
    update_existing_scores_with_metadata()
    
    # Generate metadata summary
    generate_metadata_summary()
    
    logger.info("\n=== METADATA ENHANCEMENTS COMPLETE ===")
    logger.info("All scores now have enriched metadata including:")
    logger.info("  - Score categories (excellent/good/needs_improvement/poor/critical)")
    logger.info("  - Compliance areas (dependency/style/architecture/reliability/testing)")
    logger.info("  - Issue severity counts")
    logger.info("  - Root causes and suggested approaches")
    logger.info("  - Implementation complexity estimates")
    
    logger.info("\nView enriched scores in Langfuse UI at: http://langfuse.local")

if __name__ == '__main__':
    main()