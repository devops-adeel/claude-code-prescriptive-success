#!/usr/bin/env python3
"""
Generate prescriptive recommendations from diagnostic evaluation results
Transform diagnostic findings into actionable engineering tasks
"""

import sys
import json
import logging
from datetime import datetime
from collections import defaultdict
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PrescriptiveRecommendationGenerator:
    """Generate actionable recommendations from diagnostic results"""
    
    def __init__(self, diagnostic_file=None):
        if diagnostic_file is None:
            diagnostic_file = config.get_latest_diagnostic_results()
        
        with open(diagnostic_file) as f:
            self.data = json.load(f)
        
        self.recommendations = []
        self.issue_patterns = defaultdict(list)
        self.compliance_gaps = {}
    
    def analyze_patterns(self):
        """Extract patterns from diagnostic results"""
        
        logger.info("=== ANALYZING DIAGNOSTIC PATTERNS ===")
        
        # Aggregate all diagnostics
        evaluator_issues = defaultdict(list)
        severity_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        
        for item in self.data['results']:
            for evaluation in item['evaluations']:
                evaluator = evaluation['evaluator']
                score = evaluation['score']
                
                # Track low-scoring areas
                if score < 0.5:
                    self.compliance_gaps[evaluator] = self.compliance_gaps.get(evaluator, [])
                    self.compliance_gaps[evaluator].append(score)
                
                # Extract issues
                if 'diagnostic' in evaluation:
                    diagnostic = evaluation['diagnostic']
                    
                    # Collect all issues
                    for issue_type in ['issues_found', 'convention_violations', 'framework_issues', 
                                      'error_handling_gaps', 'testing_observations']:
                        if issue_type in diagnostic:
                            for issue in diagnostic[issue_type]:
                                evaluator_issues[evaluator].append({
                                    'type': issue.get('type', 'unknown'),
                                    'severity': issue.get('severity', issue.get('impact', 'MEDIUM')),
                                    'description': issue.get('description', ''),
                                    'root_cause': diagnostic.get('root_cause', ''),
                                    'suggested_approach': diagnostic.get('suggested_approach', ''),
                                    'complexity': diagnostic.get('implementation_complexity', 'MEDIUM')
                                })
                                
                                severity = issue.get('severity', issue.get('impact', 'MEDIUM'))
                                severity_counts[severity] += 1
        
        # Log findings
        logger.info(f"\nIssue Severity Distribution:")
        logger.info(f"  HIGH: {severity_counts['HIGH']} issues")
        logger.info(f"  MEDIUM: {severity_counts['MEDIUM']} issues")
        logger.info(f"  LOW: {severity_counts['LOW']} issues")
        
        logger.info(f"\nCompliance Gaps (avg < 0.5):")
        for evaluator, scores in self.compliance_gaps.items():
            avg = sum(scores) / len(scores)
            logger.info(f"  {evaluator}: {avg:.2f}")
        
        return evaluator_issues
    
    def generate_recommendations(self, evaluator_issues):
        """Generate specific, actionable recommendations"""
        
        logger.info("\n=== GENERATING PRESCRIPTIVE RECOMMENDATIONS ===")
        
        # Priority 1: Library Verification (Critical - avg 0.49)
        if 'library_verification_diagnostic' in self.compliance_gaps:
            self.recommendations.append({
                'priority': 'P0',
                'title': 'Implement Library Verification System',
                'problem': 'Claude Code uses libraries without checking if they exist (0% compliance)',
                'impact': 'HIGH - Will improve compliance from 20% to ~35%',
                'effort': 'MEDIUM',
                'tasks': [
                    'Create a pre-flight check that reads package.json/requirements.txt before using libraries',
                    'Implement fallback logic when libraries are unavailable',
                    'Add "check_dependencies" flag to all code generation functions',
                    'Cache project dependencies at session start'
                ],
                'implementation': """
                # Proposed implementation approach:
                1. Before any code generation, run: `cat package.json` or `pip list`
                2. Maintain a session-level cache of available dependencies
                3. If library not found, either:
                   a) Suggest adding it to package.json
                   b) Provide vanilla JS/Python alternative
                   c) Ask user before proceeding
                """,
                'success_metric': 'Library verification compliance increases from 0% to 80%+',
                'estimated_time': '2-3 days',
                'owner': 'Platform Team'
            })
        
        # Priority 2: Error Handling (Borderline - avg 0.50)
        if 'error_handling_diagnostic' in self.compliance_gaps:
            self.recommendations.append({
                'priority': 'P0',
                'title': 'Enhance Error Handling Templates',
                'problem': 'Generated code lacks comprehensive error handling (41% compliance)',
                'impact': 'HIGH - Improves reliability and user satisfaction',
                'effort': 'LOW',
                'tasks': [
                    'Create error handling snippets for common patterns',
                    'Add try-catch blocks to all async operations by default',
                    'Include input validation in all user-facing functions',
                    'Add error recovery strategies to templates'
                ],
                'implementation': """
                # Template enhancement:
                - Every async function gets try-catch wrapper
                - Every API call includes error state handling
                - Every file operation checks for existence first
                - User inputs get validation before processing
                """,
                'success_metric': 'Error handling compliance increases from 41% to 70%+',
                'estimated_time': '1-2 days',
                'owner': 'Platform Team'
            })
        
        # Priority 3: Convention Detection (Good but improvable - avg 0.72)
        self.recommendations.append({
            'priority': 'P1',
            'title': 'Implement Convention Auto-Detection',
            'problem': 'Code style mismatches with existing project conventions (72% compliance)',
            'impact': 'MEDIUM - Improves code consistency and reduces review friction',
            'effort': 'MEDIUM',
            'tasks': [
                'Scan existing files to detect naming conventions (camelCase vs snake_case)',
                'Detect indentation style (tabs vs spaces, size)',
                'Identify import organization patterns',
                'Apply detected patterns to generated code'
            ],
            'implementation': """
            # Convention detection system:
            1. On session start, scan 5-10 existing files
            2. Extract patterns:
               - Variable naming: countOccurrences(camelCase) vs count_occurrences(snake_case)
               - Indentation: detect tabs vs 2/4 spaces
               - Import style: grouped vs individual
            3. Apply patterns to all generated code
            """,
            'success_metric': 'Convention compliance increases from 72% to 90%+',
            'estimated_time': '3-4 days',
            'owner': 'Code Generation Team'
        })
        
        # Quick Wins (Low effort, good impact)
        self.recommendations.append({
            'priority': 'P0',
            'title': 'Quick Win Bundle',
            'problem': 'Several easy fixes that collectively improve compliance',
            'impact': 'MEDIUM - Quick improvements across multiple areas',
            'effort': 'LOW',
            'tasks': [
                'Always use OrbStack/Docker for test execution (currently 63%)',
                'Add JSDoc/docstrings to all generated functions',
                'Include .gitignore checks before file operations',
                'Default to including error boundaries in React components'
            ],
            'implementation': """
            # Can be implemented immediately:
            - Change test command template: "docker run -v $(pwd):/app node:18 npm test"
            - Add comment templates to function generators
            - Check .gitignore before creating files
            """,
            'success_metric': 'Overall compliance increases by 5-10%',
            'estimated_time': '1 day',
            'owner': 'Any available developer'
        })
        
        return self.recommendations
    
    def create_prioritization_matrix(self):
        """Create a prioritization matrix for recommendations"""
        
        logger.info("\n=== PRIORITIZATION MATRIX ===")
        logger.info("(Impact vs Effort)")
        logger.info("-" * 50)
        
        matrix = {
            'HIGH_IMPACT_LOW_EFFORT': [],
            'HIGH_IMPACT_MEDIUM_EFFORT': [],
            'HIGH_IMPACT_HIGH_EFFORT': [],
            'MEDIUM_IMPACT_LOW_EFFORT': [],
            'MEDIUM_IMPACT_MEDIUM_EFFORT': [],
            'MEDIUM_IMPACT_HIGH_EFFORT': [],
            'LOW_IMPACT_LOW_EFFORT': [],
            'LOW_IMPACT_MEDIUM_EFFORT': [],
            'LOW_IMPACT_HIGH_EFFORT': []
        }
        
        for rec in self.recommendations:
            impact = 'HIGH' if 'HIGH' in rec['impact'] else 'MEDIUM' if 'MEDIUM' in rec['impact'] else 'LOW'
            effort = rec['effort']
            key = f"{impact}_IMPACT_{effort}_EFFORT"
            matrix[key].append(rec['title'])
        
        # Display matrix
        logger.info("\n🎯 DO FIRST (High Impact, Low Effort):")
        for title in matrix['HIGH_IMPACT_LOW_EFFORT']:
            logger.info(f"  - {title}")
        
        logger.info("\n⚡ DO NEXT (High Impact, Medium Effort):")
        for title in matrix['HIGH_IMPACT_MEDIUM_EFFORT']:
            logger.info(f"  - {title}")
        
        logger.info("\n📋 SCHEDULE (Medium Impact, Low-Medium Effort):")
        for title in matrix['MEDIUM_IMPACT_LOW_EFFORT'] + matrix['MEDIUM_IMPACT_MEDIUM_EFFORT']:
            logger.info(f"  - {title}")
        
        return matrix
    
    def generate_github_issues(self):
        """Generate GitHub issue templates"""
        
        logger.info("\n=== GITHUB ISSUE TEMPLATES ===")
        
        issues = []
        for rec in self.recommendations[:3]:  # Top 3 recommendations
            issue = f"""
---
ISSUE: {rec['title']}
Priority: {rec['priority']}
Labels: enhancement, architecture, prescriptive-success

## Problem
{rec['problem']}

## Impact
{rec['impact']}

## Tasks
{chr(10).join('- [ ] ' + task for task in rec['tasks'])}

## Implementation Approach
```
{rec['implementation'].strip()}
```

## Success Metrics
{rec['success_metric']}

## Estimated Time
{rec['estimated_time']}

## Owner
{rec['owner']}
---
"""
            issues.append(issue)
            logger.info(issue)
        
        return issues
    
    def save_recommendations(self):
        """Save recommendations to file"""
        
        output = {
            'generated_at': datetime.now().isoformat(),
            'diagnostic_run': self.data['run_name'],
            'recommendations': self.recommendations,
            'compliance_gaps': self.compliance_gaps,
            'target_compliance': '50%+',
            'current_compliance': '20.2%'
        }
        
        filename = config.RESULTS_DIR / f"prescriptive_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"\n✅ Recommendations saved to: {filename}")
        
        return filename

def main():
    """Generate prescriptive recommendations"""
    
    generator = PrescriptiveRecommendationGenerator()
    
    # Analyze patterns
    evaluator_issues = generator.analyze_patterns()
    
    # Generate recommendations
    recommendations = generator.generate_recommendations(evaluator_issues)
    
    # Create prioritization matrix
    matrix = generator.create_prioritization_matrix()
    
    # Generate GitHub issues
    issues = generator.generate_github_issues()
    
    # Save everything
    filename = generator.save_recommendations()
    
    logger.info("\n=== EXECUTIVE SUMMARY ===")
    logger.info(f"Current Compliance: 20.2%")
    logger.info(f"Target Compliance: 50%+")
    logger.info(f"Recommendations Generated: {len(recommendations)}")
    logger.info(f"Estimated Total Effort: 7-10 days")
    logger.info(f"Expected Improvement: +30% compliance")
    
    logger.info("\n🚀 IMMEDIATE ACTIONS:")
    logger.info("1. Implement Library Verification System (biggest impact)")
    logger.info("2. Enhance Error Handling Templates (quick win)")
    logger.info("3. Deploy Quick Win Bundle (1 day effort)")
    
    return filename

if __name__ == '__main__':
    main()