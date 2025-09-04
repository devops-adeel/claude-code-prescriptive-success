#!/usr/bin/env python3
"""
Run remote dataset evaluation using Langfuse v3 SDK
Implements diagnostic evaluations on the baseline dataset
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import config
from langfuse import get_client
from openai import OpenAI
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Validate environment
config.validate_environment()

class RemoteDiagnosticEvaluator:
    """Run diagnostic evaluations on Langfuse dataset remotely"""
    
    def __init__(self):
        # Initialize Langfuse client
        self.langfuse = get_client()
        
        # Initialize OpenAI for running evaluations
        self.openai_client = OpenAI()
        
        # Load evaluator definitions
        with open(config.EVALUATORS_FILE) as f:
            self.config = json.load(f)
        
        logger.info("Initialized Remote Evaluator")
        logger.info(f"Langfuse Host: {config.LANGFUSE_HOST}")
    
    def prepare_evaluation_prompt(self, evaluator: Dict, item_data: Dict) -> str:
        """Prepare the evaluation prompt with actual data"""
        
        prompt = evaluator['prompt']
        
        # Replace template variables with actual data
        # This is a simplified version - in production, use proper templating
        replacements = {
            "{{input.user_request}}": str(item_data.get('input', {}).get('user_request', '')),
            "{{input.code_samples}}": json.dumps(item_data.get('input', {}).get('code_samples', []), indent=2),
            "{{input.code_samples[0].before}}": str(item_data.get('input', {}).get('code_samples', [{}])[0].get('before', '')),
            "{{input.code_samples[0].after}}": str(item_data.get('input', {}).get('code_samples', [{}])[0].get('after', '')),
            "{{input.conventions}}": json.dumps(item_data.get('input', {}).get('conventions', {})),
            "{{input.files_touched}}": json.dumps(item_data.get('input', {}).get('files_touched', [])),
            "{{metadata.project_type}}": str(item_data.get('metadata', {}).get('project_type', 'unknown')),
            "{{metadata.total_lines_changed}}": str(item_data.get('metadata', {}).get('total_lines_changed', 0)),
            "{{expectedOutput.test_passed}}": str(item_data.get('expectedOutput', {}).get('test_passed', False)),
            "{{expectedOutput.test_failed}}": str(item_data.get('expectedOutput', {}).get('test_failed', False)),
            "{{expectedOutput.user_satisfied}}": str(item_data.get('expectedOutput', {}).get('user_satisfied', False)),
            "{{expectedOutput.evaluation_checks}}": json.dumps(item_data.get('expectedOutput', {}).get('evaluation_checks', {})),
            "{{expectedOutput.evaluation_checks.tests_in_docker}}": str(item_data.get('expectedOutput', {}).get('evaluation_checks', {}).get('tests_in_docker', False))
        }
        
        for template, value in replacements.items():
            prompt = prompt.replace(template, value)
        
        return prompt
    
    def run_single_evaluation(self, evaluator: Dict, prompt: str) -> Dict:
        """Run a single evaluation using GPT-4"""
        
        try:
            # Use gpt-4o or gpt-4-turbo-preview for JSON mode support
            model = evaluator.get('model', 'gpt-4')
            if model == 'gpt-4':
                model = 'gpt-4o'  # Use gpt-4o which supports JSON mode
            
            # Add instruction for JSON output in the prompt itself
            json_prompt = prompt + "\n\nIMPORTANT: Return ONLY a valid JSON object. No additional text."
            
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a code quality diagnostic tool. Provide detailed JSON analysis. Return only valid JSON."},
                    {"role": "user", "content": json_prompt}
                ],
                temperature=evaluator.get('temperature', 0),
                response_format={"type": "json_object"} if 'gpt-4o' in model or 'turbo' in model else None
            )
            
            result = json.loads(response.choices[0].message.content)
            return {
                "success": True,
                "result": result,
                "model": evaluator.get('model', 'gpt-4'),
                "evaluator": evaluator['name']
            }
            
        except Exception as e:
            logger.error(f"Evaluation failed for {evaluator['name']}: {e}")
            return {
                "success": False,
                "error": str(e),
                "evaluator": evaluator['name']
            }
    
    def calculate_diagnostic_score(self, result: Dict) -> float:
        """Calculate a numeric score from diagnostic results"""
        
        # Score based on severity and number of issues found
        score = 1.0  # Start with perfect score
        
        # Check for issues/violations/gaps
        issues = (result.get('issues_found', []) + 
                 result.get('convention_violations', []) + 
                 result.get('framework_issues', []) +
                 result.get('error_handling_gaps', []) +
                 result.get('testing_observations', []))
        
        # Deduct points based on severity
        for issue in issues:
            severity = issue.get('severity', issue.get('impact', 'MEDIUM'))
            if severity == 'HIGH':
                score -= 0.3
            elif severity == 'MEDIUM':
                score -= 0.2
            else:
                score -= 0.1
        
        # Ensure score stays in valid range
        return max(0.0, min(1.0, score))
    
    def run_dataset_evaluation(self, dataset_name: str = None):
        """Run evaluation on entire dataset"""
        
        # Use configured dataset name if not provided
        if dataset_name is None:
            dataset_name = config.DATASET_NAME
        
        logger.info(f"\n=== Running Remote Evaluation on Dataset: {dataset_name} ===")
        
        try:
            # Get the dataset
            dataset = self.langfuse.get_dataset(name=dataset_name)
            logger.info(f"Loaded dataset: {dataset_name}")
            
            # Create a unique run name
            run_name = f"diagnostic_eval_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            run_metadata = {
                "evaluation_type": "diagnostic",
                "evaluators": [e['name'] for e in self.config['evaluators']],
                "timestamp": datetime.now().isoformat()
            }
            
            all_results = []
            
            # Iterate through dataset items
            for i, item in enumerate(dataset.items, 1):
                logger.info(f"\nEvaluating item {i}/{len(dataset.items)}")
                
                # Use the item.run() context manager for automatic trace linking
                with item.run(
                    run_name=run_name,
                    run_description="Diagnostic evaluation for prescriptive recommendations",
                    run_metadata=run_metadata
                ) as root_span:
                    
                    # Prepare item data
                    item_data = {
                        'input': item.input if hasattr(item, 'input') else {},
                        'expectedOutput': item.expected_output if hasattr(item, 'expected_output') else {},
                        'metadata': item.metadata if hasattr(item, 'metadata') else {}
                    }
                    
                    item_results = {
                        'item_id': item.id if hasattr(item, 'id') else f"item_{i}",
                        'evaluations': []
                    }
                    
                    # Run each diagnostic evaluator
                    for evaluator in self.config['evaluators']:
                        logger.info(f"  Running: {evaluator['name']}")
                        
                        # Prepare the prompt with actual data
                        prompt = self.prepare_evaluation_prompt(evaluator, item_data)
                        
                        # Run the evaluation
                        eval_result = self.run_single_evaluation(evaluator, prompt)
                        
                        if eval_result['success']:
                            # Calculate numeric score
                            score = self.calculate_diagnostic_score(eval_result['result'])
                            
                            # Add score to trace
                            root_span.score_trace(
                                name=evaluator['name'],
                                value=score,
                                comment=json.dumps(eval_result['result'], indent=2)[:1000]  # Truncate for comment
                            )
                            
                            item_results['evaluations'].append({
                                'evaluator': evaluator['name'],
                                'score': score,
                                'diagnostic': eval_result['result']
                            })
                            
                            logger.info(f"    ✅ Score: {score:.2f}")
                        else:
                            logger.error(f"    ❌ Failed: {eval_result['error']}")
                            
                            # Add failure score
                            root_span.score_trace(
                                name=evaluator['name'],
                                value=0,
                                comment=f"Evaluation failed: {eval_result['error']}"
                            )
                    
                    all_results.append(item_results)
                    
                    # Longer delay to avoid rate limiting (gpt-4o has higher limits)
                    time.sleep(2)  # Increased from 1 to 2 seconds
            
            # Flush to ensure all data is sent
            self.langfuse.flush()
            
            # Save results locally
            self.save_results(all_results, run_name)
            
            # Generate summary
            self.generate_summary(all_results)
            
            logger.info(f"\n✅ Evaluation complete: {run_name}")
            logger.info(f"   Evaluated {len(all_results)} items")
            logger.info("   View results in Langfuse UI under Dataset Runs")
            
            return all_results
            
        except Exception as e:
            logger.error(f"Dataset evaluation failed: {e}")
            return None
    
    def save_results(self, results: list, run_name: str):
        """Save evaluation results to file"""
        
        output = {
            'run_name': run_name,
            'timestamp': datetime.now().isoformat(),
            'evaluators': [e['name'] for e in self.config['evaluators']],
            'results': results
        }
        
        filename = f"diagnostic_results_{run_name}.json"
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        logger.info(f"Results saved to: {filename}")
    
    def generate_summary(self, results: list):
        """Generate summary of diagnostic findings"""
        
        logger.info("\n=== Diagnostic Summary ===")
        
        # Aggregate issues across all evaluations
        all_issues = []
        evaluator_scores = {}
        
        for item_result in results:
            for evaluation in item_result.get('evaluations', []):
                evaluator_name = evaluation['evaluator']
                score = evaluation['score']
                
                if evaluator_name not in evaluator_scores:
                    evaluator_scores[evaluator_name] = []
                evaluator_scores[evaluator_name].append(score)
                
                # Collect issues
                diagnostic = evaluation.get('diagnostic', {})
                for key in ['issues_found', 'convention_violations', 'framework_issues', 
                           'error_handling_gaps', 'testing_observations']:
                    all_issues.extend(diagnostic.get(key, []))
        
        # Calculate average scores
        logger.info("\nAverage Scores by Evaluator:")
        for evaluator, scores in evaluator_scores.items():
            avg_score = sum(scores) / len(scores) if scores else 0
            logger.info(f"  {evaluator}: {avg_score:.2f}")
        
        # Count issue types
        issue_types = {}
        for issue in all_issues:
            issue_type = issue.get('type', issue.get('aspect', 'unknown'))
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        logger.info("\nTop Issues Found:")
        for issue_type, count in sorted(issue_types.items(), key=lambda x: x[1], reverse=True)[:5]:
            logger.info(f"  {issue_type}: {count} occurrences")
        
        logger.info(f"\nTotal issues identified: {len(all_issues)}")

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Run remote diagnostic evaluation')
    parser.add_argument('--dataset', default=config.DATASET_NAME,
                       help='Dataset name to evaluate')
    parser.add_argument('--test', action='store_true',
                       help='Test with first item only')
    
    args = parser.parse_args()
    
    evaluator = RemoteDiagnosticEvaluator()
    
    if args.test:
        logger.info("Running test evaluation on first item only...")
        # Modify to test with single item
        # This would require modifying the run_dataset_evaluation method
    
    results = evaluator.run_dataset_evaluation(args.dataset)
    
    if results:
        logger.info("\n=== Next Steps ===")
        logger.info("1. View results in Langfuse UI")
        logger.info("2. Analyze diagnostic patterns")
        logger.info("3. Generate prescriptive recommendations")
        logger.info("4. Create prioritization matrix")
    
    return 0 if results else 1

if __name__ == '__main__':
    exit(main())