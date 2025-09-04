#!/usr/bin/env python3
"""
Automated Langfuse API credential setup using 1Password CLI
Retrieves credentials programmatically and validates connection
"""

import os
import sys
import json
import subprocess
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_1password_credentials():
    """Retrieve Langfuse credentials from 1Password"""
    
    logger.info("Retrieving Langfuse credentials from 1Password...")
    
    try:
        # Get the entire item as JSON
        cmd = [
            "op", "item", "get", "fzzfmrrdmyd3ahe536thp2k7du",
            "--vault", "HomeLab",
            "--account", "my.1password.com",
            "--format", "json"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error(f"Failed to retrieve credentials: {result.stderr}")
            return None
        
        item = json.loads(result.stdout)
        
        # Extract the specific fields
        credentials = {}
        for field in item.get('fields', []):
            label = field.get('label', '')
            value = field.get('value', '')
            
            if label == 'public-key':
                credentials['LANGFUSE_PUBLIC_KEY'] = value
            elif label == 'secret-key':
                credentials['LANGFUSE_SECRET_KEY'] = value
            elif label == 'host':
                credentials['LANGFUSE_HOST'] = value
        
        # Validate we got the required fields
        if not credentials.get('LANGFUSE_PUBLIC_KEY') or not credentials.get('LANGFUSE_SECRET_KEY'):
            logger.error("Missing required credentials in 1Password item")
            return None
        
        # Set default host if not provided
        if not credentials.get('LANGFUSE_HOST'):
            credentials['LANGFUSE_HOST'] = 'https://cloud.langfuse.com'
        
        logger.info("✅ Successfully retrieved credentials from 1Password")
        return credentials
        
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse 1Password response: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error retrieving credentials: {e}")
        return None

def setup_environment(credentials):
    """Set up environment variables and .env file"""
    
    # Create .env file
    env_file = Path(".env")
    env_content = f"""# Langfuse API Credentials (auto-generated from 1Password)
LANGFUSE_PUBLIC_KEY={credentials['LANGFUSE_PUBLIC_KEY']}
LANGFUSE_SECRET_KEY={credentials['LANGFUSE_SECRET_KEY']}
LANGFUSE_HOST={credentials['LANGFUSE_HOST']}
"""
    
    # Write to .env file
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    logger.info(f"✅ Credentials saved to {env_file}")
    
    # Set environment variables for current session
    for key, value in credentials.items():
        os.environ[key] = value
    
    logger.info("✅ Environment variables set")
    
    return True

def validate_connection(credentials):
    """Test Langfuse connection with retrieved credentials"""
    
    logger.info("Testing Langfuse connection...")
    
    try:
        from langfuse import Langfuse
    except ImportError:
        logger.warning("Langfuse library not installed. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "langfuse"], check=True)
        from langfuse import Langfuse
    
    try:
        client = Langfuse(
            public_key=credentials['LANGFUSE_PUBLIC_KEY'],
            secret_key=credentials['LANGFUSE_SECRET_KEY'],
            host=credentials['LANGFUSE_HOST']
        )
        
        # Test by creating a simple dataset (we can delete it later if needed)
        test_dataset_name = "_connection_test_delete_me"
        client.create_dataset(
            name=test_dataset_name,
            description="Test dataset for connection validation"
        )
        
        logger.info("✅ Successfully connected to Langfuse and created test dataset")
        logger.info(f"   Host: {credentials['LANGFUSE_HOST']}")
        logger.info(f"   Public Key: {credentials['LANGFUSE_PUBLIC_KEY'][:10]}...")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Connection validation failed: {e}")
        return False

def main():
    """Main entry point"""
    
    logger.info("=== Automated Langfuse Setup ===")
    
    # Step 1: Retrieve credentials
    credentials = get_1password_credentials()
    if not credentials:
        logger.error("Failed to retrieve credentials from 1Password")
        sys.exit(1)
    
    # Step 2: Set up environment
    if not setup_environment(credentials):
        logger.error("Failed to set up environment")
        sys.exit(1)
    
    # Step 3: Validate connection
    if not validate_connection(credentials):
        logger.error("Failed to validate Langfuse connection")
        sys.exit(1)
    
    logger.info("\n=== Setup Complete ===")
    logger.info("✅ Langfuse credentials configured and validated")
    logger.info("\nNext steps:")
    logger.info("1. Upload dataset: python3 upload_to_langfuse.py --dataset langfuse_dataset_v2.json")
    logger.info("2. Create evaluators: python3 create_diagnostic_evaluators.py")
    logger.info("3. Run evaluations and analyze results")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())