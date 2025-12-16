"""Base ClickUp API client"""

import time
import requests
from typing import Dict, Any, Optional
import logging

from ..utils.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)


class ClickUpClient:
    """Base client for ClickUp API interactions."""
    
    BASE_URL = "https://api.clickup.com/api/v2"
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize ClickUp client.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.api_token = config['clickup']['api_token']
        self.space_id = config['clickup']['space_id']
        self.rate_limiter = RateLimiter(config)
        
        self.headers = {
            "Authorization": self.api_token,
            "Content-Type": "application/json"
        }
        
        logger.info(f" ClickUp client initialized (Space ID: {self.space_id})")
    
    def api_call(
        self, 
        method: str, 
        path: str, 
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        Make rate-limited API call with retries.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            path: API endpoint path
            **kwargs: Additional request parameters
            
        Returns:
            JSON response dict or None on failure
        """
        url = f"{self.BASE_URL}{path}"
        
        for retry in range(self.rate_limiter.max_retries):
            self.rate_limiter.wait_if_needed()
            
            try:
                response = requests.request(
                    method, 
                    url, 
                    headers=self.headers, 
                    **kwargs
                )
                
                if response.status_code == 429:
                    self.rate_limiter.handle_429(retry)
                    continue
                
                if response.status_code >= 400:
                    logger.error(
                        f" {method} {path} -> {response.status_code}: "
                        f"{response.text[:200]}"
                    )
                    return None
                
                try:
                    return response.json() if response.text else {}
                except ValueError as e:
                    logger.error(f" Failed to parse JSON response: {e}")
                    return None
            
            except requests.RequestException as e:
                logger.error(f" Request failed: {e}")
                if retry < self.rate_limiter.max_retries - 1:
                    time.sleep(2 ** retry)
                    continue
                return None
        
        return None
    
    def test_connection(self) -> bool:
        """
        Test API connection and permissions.
        
        Returns:
            True if connection successful
        """
        data = self.api_call("GET", f"/space/{self.space_id}")
        if data:
            self.config['space_name'] = data.get('name', 'Unknown')
            logger.info(f" Connected to space: {self.config['space_name']}")
            return True
        logger.error(" Failed to connect to ClickUp")
        return False
    
    def get_space_info(self) -> Optional[Dict[str, Any]]:
        """
        Get space information.
        
        Returns:
            Space info dict or None
        """
        return self.api_call("GET", f"/space/{self.space_id}")
    
    def get_folders(self) -> list:
        """
        Get all folders in the space.
        
        Returns:
            List of folder dicts
        """
        data = self.api_call("GET", f"/space/{self.space_id}/folder")
        return data.get("folders", []) if data else []
    
    def get_lists_in_folder(self, folder_id: str) -> list:
        """
        Get all lists in a folder.
        
        Args:
            folder_id: Folder ID
            
        Returns:
            List of list dicts
        """
        data = self.api_call("GET", f"/folder/{folder_id}/list")
        return data.get("lists", []) if data else []
    
    def get_tasks_in_list(self, list_id: str, archived: bool = False) -> list:
        """
        Get all tasks in a list.
        
        Args:
            list_id: List ID
            archived: Include archived tasks
            
        Returns:
            List of task dicts
        """
        archived_param = "true" if archived else "false"
        data = self.api_call("GET", f"/list/{list_id}/task?archived={archived_param}")
        return data.get("tasks", []) if data else []
