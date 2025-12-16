#!/usr/bin/env python3
"""
Interactive configuration setup for ClickUp automation
"""

import os
import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.config import ConfigManager
from src.utils.logger import setup_logger, get_logger

setup_logger('configure')
logger = get_logger('configure')


def test_api_token(token):
    """Test if API token is valid"""
    import requests
    
    headers = {"Authorization": token}
    try:
        response = requests.get(
            "https://api.clickup.com/api/v2/team",
            headers=headers
        )
        return response.status_code == 200
    except:
        return False


def get_teams(token):
    """Get available teams"""
    import requests
    import json
    
    headers = {"Authorization": token}
    try:
        response = requests.get(
            "https://api.clickup.com/api/v2/team",
            headers=headers
        )
        if response.status_code == 200:
            try:
                return response.json().get("teams", [])
            except (ValueError, json.JSONDecodeError) as e:
                logger.warning(f" Failed to parse teams response: {e}")
                return []
    except Exception as e:
        logger.warning(f" Failed to get teams: {e}")
        pass
    return []


def get_spaces(token, team_id):
    """Get available spaces for a team"""
    import requests
    import json
    
    headers = {"Authorization": token}
    try:
        response = requests.get(
            f"https://api.clickup.com/api/v2/team/{team_id}/space",
            headers=headers
        )
        if response.status_code == 200:
            try:
                return response.json().get("spaces", [])
            except (ValueError, json.JSONDecodeError) as e:
                logger.warning(f" Failed to parse spaces response: {e}")
                return []
    except Exception as e:
        logger.warning(f" Failed to get spaces: {e}")
        pass
    return []


def main():
    logger.info(" ClickUp Automation Configuration Setup")
    logger.info("="*60)
    
    # Check for existing .env
    env_path = Path(".env")
    if env_path.exists():
        logger.info("  .env file already exists")
        response = input("Do you want to reconfigure? (y/n): ").lower()
        if response != 'y':
            logger.info("Configuration cancelled")
            return 0
    
    # Get API token
    logger.info("\n Step 1: ClickUp API Token")
    logger.info("Get your API token from: https://app.clickup.com/settings/apps")
    
    api_token = input("Enter your ClickUp API token: ").strip()
    if not api_token:
        logger.error(" API token is required")
        return 1
    
    # Test token
    logger.info(" Testing API token...")
    if not test_api_token(api_token):
        logger.error(" Invalid API token or connection failed")
        return 1
    logger.info(" API token is valid")
    
    # Get teams
    logger.info("\n Step 2: Select Workspace")
    logger.info("Fetching your workspaces...")
    
    teams = get_teams(api_token)
    if not teams:
        logger.error(" No teams found or error fetching teams")
        return 1
    
    logger.info("\nAvailable workspaces:")
    for i, team in enumerate(teams, 1):
        logger.info(f"  {i}. {team['name']} (ID: {team['id']})")
    
    team_choice = input(f"\nSelect workspace (1-{len(teams)}): ").strip()
    try:
        team_idx = int(team_choice) - 1
        if team_idx < 0 or team_idx >= len(teams):
            raise ValueError()
        selected_team = teams[team_idx]
        team_id = selected_team['id']
        logger.info(f" Selected: {selected_team['name']}")
    except:
        logger.error(" Invalid selection")
        return 1
    
    # Get spaces
    logger.info("\n Step 3: Select Space")
    logger.info("Fetching spaces...")
    
    spaces = get_spaces(api_token, team_id)
    if not spaces:
        logger.error(" No spaces found or error fetching spaces")
        return 1
    
    logger.info("\nAvailable spaces:")
    for i, space in enumerate(spaces, 1):
        logger.info(f"  {i}. {space['name']} (ID: {space['id']})")
    
    space_choice = input(f"\nSelect space (1-{len(spaces)}): ").strip()
    try:
        space_idx = int(space_choice) - 1
        if space_idx < 0 or space_idx >= len(spaces):
            raise ValueError()
        selected_space = spaces[space_idx]
        space_id = selected_space['id']
        logger.info(f" Selected: {selected_space['name']}")
    except:
        logger.error(" Invalid selection")
        return 1
    
    # LLM Configuration
    logger.info("\n Step 4: LLM Configuration (Optional)")
    logger.info("Enable LLM for intelligent document processing?")
    enable_llm = input("Enable LLM? (y/n): ").lower() == 'y'
    
    openai_key = ""
    anthropic_key = ""
    gemini_key = ""
    llm_provider = "openai"
    llm_model = "gpt-4"
    
    if enable_llm:
        logger.info("\nSelect LLM provider:")
        logger.info("  1. OpenAI (GPT-4, GPT-3.5)")
        logger.info("  2. Anthropic (Claude)")
        logger.info("  3. Google Gemini")
        
        provider_choice = input("Select provider (1-3): ").strip()
        
        if provider_choice == "1":
            llm_provider = "openai"
            logger.info("\nGet your OpenAI API key from: https://platform.openai.com/api-keys")
            openai_key = input("Enter OpenAI API key (or leave blank to skip): ").strip()
            
            if openai_key:
                logger.info("Select model:")
                logger.info("  1. gpt-4 (recommended)")
                logger.info("  2. gpt-3.5-turbo (faster, cheaper)")
                model_choice = input("Select model (1-2): ").strip()
                llm_model = "gpt-4" if model_choice == "1" else "gpt-3.5-turbo"
        
        elif provider_choice == "2":
            llm_provider = "anthropic"
            logger.info("\nGet your Anthropic API key from: https://console.anthropic.com/")
            anthropic_key = input("Enter Anthropic API key (or leave blank to skip): ").strip()
            
            if anthropic_key:
                logger.info("Select model:")
                logger.info("  1. claude-3-opus-20240229 (most capable)")
                logger.info("  2. claude-3-sonnet-20240229 (balanced)")
                logger.info("  3. claude-3-haiku-20240307 (fastest)")
                model_choice = input("Select model (1-3): ").strip()
                models = {
                    "1": "claude-3-opus-20240229",
                    "2": "claude-3-sonnet-20240229",
                    "3": "claude-3-haiku-20240307"
                }
                llm_model = models.get(model_choice, "claude-3-sonnet-20240229")
        
        elif provider_choice == "3":
            llm_provider = "gemini"
            logger.info("\nGet your Gemini API key from: https://makersuite.google.com/app/apikey")
            gemini_key = input("Enter Gemini API key (or leave blank to skip): ").strip()
            
            if gemini_key:
                logger.info("Select model:")
                logger.info("  1. gemini-1.5-pro (recommended, latest)")
                logger.info("  2. gemini-pro (classic)")
                model_choice = input("Select model (1-2): ").strip()
                llm_model = "gemini-1.5-pro" if model_choice == "1" else "gemini-pro"
    
    # Save .env file
    logger.info("\n Saving configuration...")
    
    env_content = f"""# ClickUp Configuration
CLICKUP_API_TOKEN={api_token}
TEAM_ID={team_id}
SPACE_ID={space_id}

# LLM Configuration
LLM_ENABLED={'true' if enable_llm else 'false'}
LLM_PROVIDER={llm_provider}
LLM_MODEL={llm_model}
"""
    
    if openai_key:
        env_content += f"OPENAI_API_KEY={openai_key}\n"
    if anthropic_key:
        env_content += f"ANTHROPIC_API_KEY={anthropic_key}\n"
    if gemini_key:
        env_content += f"GEMINI_API_KEY={gemini_key}\n"
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    logger.info(" Configuration saved to .env")
    
    # Create default config.yaml
    logger.info("\n Creating config.yaml...")
    ConfigManager.create_default_config()
    logger.info(" Default configuration saved to config.yaml")
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info(" Configuration Complete!")
    logger.info("="*60)
    logger.info(f"Workspace: {selected_team['name']}")
    logger.info(f"Space: {selected_space['name']}")
    logger.info(f"LLM Enabled: {'Yes' if enable_llm else 'No'}")
    if enable_llm:
        logger.info(f"LLM Provider: {llm_provider}")
        logger.info(f"LLM Model: {llm_model}")
    
    logger.info("\n Next steps:")
    logger.info("  1. Test connection: python main.py test")
    logger.info("  2. Import tasks: python main.py import --document your_prd.md")
    logger.info("  3. Run pipeline: python main.py pipeline --document your_prd.md")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
