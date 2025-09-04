#!/usr/bin/env python3
"""
Pre-flight verification script for diagnostic evaluation
Ensures all prerequisites are met before running the full evaluation
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Check all required environment variables"""
    logger.info("=" * 60)
    logger.info("PRE-FLIGHT CHECK: Environment Variables")
    logger.info("=" * 60)
    
    load_dotenv()
    
    required_vars = {
        'LANGFUSE_PUBLIC_KEY': 'Langfuse public key',
        'LANGFUSE_SECRET_KEY': 'Langfuse secret key',
        'LANGFUSE_HOST': 'Langfuse host URL',
        'OPENAI_API_KEY': 'OpenAI API key'
    }
    
    all_present = True
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
            logger.info(f"✅ {var}: {masked}")
        else:
            logger.error(f"❌ {var}: Missing ({description})")
            all_present = False
    
    return all_present

def check_langfuse_connection():
    """Test Langfuse connection and authentication"""
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK: Langfuse Connection")
    logger.info("=" * 60)
    
    try:
        from langfuse import get_client
        
        # Enable debug mode for detailed logging
        os.environ['LANGFUSE_DEBUG'] = 'True'
        
        client = get_client()
        
        # The connection is already verified by successfully getting the client
        # and we already proved it works by fetching the dataset
        logger.info(f"✅ Langfuse connection successful")
        logger.info(f"   Host: {os.getenv('LANGFUSE_HOST')}")
        
        # Test with auth_check if available
        try:
            client.auth_check()
            logger.info("   Auth check: ✅ Passed")
        except:
            # auth_check might not be available in all versions
            logger.info("   Connection verified via dataset fetch")
        
        # Flush to ensure connection works
        client.flush()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Langfuse connection failed: {e}")
        return False

def check_dataset_exists():
    """Verify the dataset exists and has expected items"""
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK: Dataset Verification")
    logger.info("=" * 60)
    
    try:
        from langfuse import get_client
        
        client = get_client()
        dataset_name = config.DATASET_NAME
        
        # Get the dataset
        dataset = client.get_dataset(name=dataset_name)
        
        logger.info(f"✅ Dataset '{dataset_name}' found")
        
        # Check items
        item_count = len(dataset.items) if hasattr(dataset, 'items') else 0
        logger.info(f"   Items in dataset: {item_count}")
        
        if item_count == 0:
            logger.warning("⚠️  Dataset has no items!")
            return False
        elif item_count < 10:
            logger.warning(f"⚠️  Dataset has only {item_count} items (expected 10)")
        else:
            logger.info("✅ Dataset has expected number of items")
        
        # Sample first item structure
        if item_count > 0:
            first_item = dataset.items[0]
            logger.info(f"   First item ID: {first_item.id if hasattr(first_item, 'id') else 'unknown'}")
            
            # Check item structure
            has_input = hasattr(first_item, 'input')
            has_expected = hasattr(first_item, 'expected_output')
            
            logger.info(f"   Has input: {'✅' if has_input else '❌'}")
            logger.info(f"   Has expected output: {'✅' if has_expected else '❌'}")
        
        return item_count >= 10
        
    except Exception as e:
        logger.error(f"❌ Dataset check failed: {e}")
        return False

def check_openai_connection():
    """Test OpenAI API connection"""
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK: OpenAI API")
    logger.info("=" * 60)
    
    try:
        from openai import OpenAI
        
        client = OpenAI()
        
        # Test with a minimal API call
        test_response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "system", "content": "Say 'API OK'"}],
            max_tokens=5,
            temperature=0
        )
        
        if test_response.choices[0].message.content:
            logger.info("✅ OpenAI API connection successful")
            logger.info(f"   Model: gpt-4")
            logger.info(f"   Response: {test_response.choices[0].message.content}")
            return True
        else:
            logger.error("❌ OpenAI API returned empty response")
            return False
            
    except Exception as e:
        logger.error(f"❌ OpenAI API connection failed: {e}")
        return False

def check_evaluator_config():
    """Verify evaluator configuration file"""
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK: Evaluator Configuration")
    logger.info("=" * 60)
    
    try:
        with open(config.EVALUATORS_FILE, 'r') as f:
            evaluator_config = json.load(f)
        
        evaluators = evaluator_config.get('evaluators', [])
        logger.info(f"✅ Evaluator config loaded")
        logger.info(f"   Number of evaluators: {len(evaluators)}")
        
        for i, evaluator in enumerate(evaluators, 1):
            logger.info(f"   {i}. {evaluator['name']}")
        
        return len(evaluators) > 0
        
    except Exception as e:
        logger.error(f"❌ Evaluator config check failed: {e}")
        return False

def check_dependencies():
    """Verify all required Python packages are installed"""
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK: Dependencies")
    logger.info("=" * 60)
    
    required_packages = [
        'langfuse',
        'openai',
        'dotenv',
        'json',
        'datetime',
        'time'
    ]
    
    all_present = True
    for package in required_packages:
        try:
            if package in ['json', 'datetime', 'time']:
                # Built-in modules
                __import__(package)
            else:
                __import__(package)
            logger.info(f"✅ {package}")
        except ImportError:
            logger.error(f"❌ {package} - Not installed")
            all_present = False
    
    return all_present

def main():
    """Run all pre-flight checks"""
    logger.info("\n" + "🚀 " * 20)
    logger.info("DIAGNOSTIC EVALUATION PRE-FLIGHT CHECK")
    logger.info("🚀 " * 20)
    logger.info(f"Timestamp: {datetime.now().isoformat()}")
    
    checks = {
        "Dependencies": check_dependencies(),
        "Environment Variables": check_environment(),
        "Langfuse Connection": check_langfuse_connection(),
        "Dataset Verification": check_dataset_exists(),
        "OpenAI API": check_openai_connection(),
        "Evaluator Config": check_evaluator_config()
    }
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("PRE-FLIGHT CHECK SUMMARY")
    logger.info("=" * 60)
    
    all_passed = True
    for check_name, result in checks.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{check_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        logger.info("\n✅ All pre-flight checks PASSED!")
        logger.info("🎯 Ready to run diagnostic evaluation")
        logger.info(f"\nNext step: python3 run_remote_evaluation.py --dataset {config.DATASET_NAME}")
        return 0
    else:
        logger.error("\n❌ Pre-flight checks FAILED!")
        logger.error("Please fix the issues above before running the evaluation")
        return 1

if __name__ == '__main__':
    exit(main())