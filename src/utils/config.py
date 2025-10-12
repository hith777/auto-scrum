"""Configuration management for ClickUp automation"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class ConfigManager:
    """Manages configuration from YAML and environment variables"""
    
    DEFAULT_CONFIG = {
        'clickup': {
            'team_id': None,
            'space_id': None,
            'folders': ['Architecture', 'Development', 'Business'],
            'rate_limits': {
                'requests_per_minute': 60,
                'requests_per_hour': 300,
                'delay_between_calls': 0.3,
                'exponential_backoff': True,
                'max_retries': 3
            },
            'import': {
                'skip_duplicates': True,
                'create_missing_folders': True,
                'create_missing_lists': True,
                'default_status': 'to do',
                'default_priority': 'Medium'
            }
        },
        'llm': {
            'provider': 'openai',  # openai, anthropic, or custom
            'model': 'gpt-4',
            'temperature': 0.7,
            'max_tokens': 2000,
            'enabled': True
        },
        'parsing': {
            'header_mapping': {
                'h1': 'folder',
                'h2': 'list',
                'h3': 'task',
                'h4': 'subtask'
            },
            'priority_keywords': {
                'urgent': ['urgent', 'critical', 'p0', 'P0'],
                'high': ['high priority', 'p1', 'P1', 'important'],
                'medium': ['medium', 'p2', 'P2', 'normal'],
                'low': ['low priority', 'p3', 'P3', 'nice to have']
            },
            'task_markers': ['[ ]', '[x]', '- [ ]', '- [x]', 'TODO:', 'TASK:']
        },
        'logging': {
            'level': 'INFO',
            'file': 'logs/automation.log',
            'console': True
        }
    }
    
    @classmethod
    def load_config(cls, config_path: str = 'config.yaml') -> Dict[str, Any]:
        """
        Load configuration from YAML and environment variables.
        
        Args:
            config_path: Path to YAML config file
            
        Returns:
            Complete configuration dictionary
            
        Raises:
            ValueError: If required configuration is missing
        """
        config = cls.DEFAULT_CONFIG.copy()
        
        # Load from YAML if exists
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r') as f:
                yaml_config = yaml.safe_load(f)
                if yaml_config:
                    config = cls._deep_merge(config, yaml_config)
        
        # Override with environment variables
        config['clickup']['api_token'] = os.getenv('CLICKUP_API_TOKEN')
        if os.getenv('TEAM_ID'):
            config['clickup']['team_id'] = os.getenv('TEAM_ID')
        if os.getenv('SPACE_ID'):
            config['clickup']['space_id'] = os.getenv('SPACE_ID')
            
        # LLM configuration
        if os.getenv('OPENAI_API_KEY'):
            config['llm']['openai_api_key'] = os.getenv('OPENAI_API_KEY')
        if os.getenv('ANTHROPIC_API_KEY'):
            config['llm']['anthropic_api_key'] = os.getenv('ANTHROPIC_API_KEY')
        if os.getenv('LLM_PROVIDER'):
            config['llm']['provider'] = os.getenv('LLM_PROVIDER')
        if os.getenv('LLM_MODEL'):
            config['llm']['model'] = os.getenv('LLM_MODEL')
        
        # Validate required fields
        if not config['clickup']['api_token']:
            raise ValueError("CLICKUP_API_TOKEN not found in environment")
        if not config['clickup']['space_id']:
            raise ValueError("SPACE_ID not configured")
        
        return config
    
    @classmethod
    def save_config(cls, config: Dict[str, Any], config_path: str = 'config.yaml') -> None:
        """
        Save configuration to YAML file.
        
        Args:
            config: Configuration dictionary
            config_path: Path to save config file
        """
        config_file = Path(config_path)
        config_file.parent.mkdir(exist_ok=True, parents=True)
        
        # Remove sensitive data before saving
        save_config = cls._deep_merge({}, config)
        if 'api_token' in save_config.get('clickup', {}):
            del save_config['clickup']['api_token']
        if 'openai_api_key' in save_config.get('llm', {}):
            del save_config['llm']['openai_api_key']
        if 'anthropic_api_key' in save_config.get('llm', {}):
            del save_config['llm']['anthropic_api_key']
        
        with open(config_file, 'w') as f:
            yaml.dump(save_config, f, default_flow_style=False, sort_keys=False)
    
    @classmethod
    def create_default_config(cls, config_path: str = 'config.yaml') -> str:
        """
        Create default configuration file.
        
        Args:
            config_path: Path for config file
            
        Returns:
            Path to created config file
        """
        cls.save_config(cls.DEFAULT_CONFIG, config_path)
        return config_path
    
    @staticmethod
    def _deep_merge(base: Dict, override: Dict) -> Dict:
        """
        Deep merge two dictionaries.
        
        Args:
            base: Base dictionary
            override: Dictionary to merge into base
            
        Returns:
            Merged dictionary
        """
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigManager._deep_merge(result[key], value)
            else:
                result[key] = value
        return result
    
    @classmethod
    def get(cls, config: Dict[str, Any], key_path: str, default: Any = None) -> Any:
        """
        Get nested config value using dot notation.
        
        Args:
            config: Configuration dictionary
            key_path: Dot-separated path (e.g., 'clickup.rate_limits.requests_per_minute')
            default: Default value if key not found
            
        Returns:
            Config value or default
        """
        keys = key_path.split('.')
        value = config
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        return value
