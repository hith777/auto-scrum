"""Folder management for ClickUp"""

import logging
from typing import Dict, Optional

from .client import ClickUpClient
from ..utils.config import ConfigManager

logger = logging.getLogger(__name__)


class FolderManager:
    """Manage ClickUp folders and lists."""
    
    def __init__(self, client: ClickUpClient):
        """
        Initialize folder manager.
        
        Args:
            client: ClickUp client instance
        """
        self.client = client
        self.config = client.config
        
        # Cache for folder/list IDs to reduce API calls
        self.folder_cache: Dict[str, str] = {}
        self.list_cache: Dict[str, str] = {}
    
    def ensure_folder(self, folder_name: str) -> Optional[str]:
        """
        Get or create folder.
        
        Args:
            folder_name: Name of folder
            
        Returns:
            Folder ID or None on failure
        """
        if folder_name in self.folder_cache:
            return self.folder_cache[folder_name]
        
        # Get existing folders
        folders = self.client.get_folders()
        for folder in folders:
            if folder["name"].strip().lower() == folder_name.strip().lower():
                folder_id = folder["id"]
                self.folder_cache[folder_name] = folder_id
                logger.debug(f" Found existing folder: {folder_name}")
                return folder_id
        
        # Create if not exists and allowed
        if ConfigManager.get(self.config, 'clickup.import.create_missing_folders', True):
            logger.info(f" Creating folder: {folder_name}")
            data = self.client.api_call(
                "POST", 
                f"/space/{self.client.space_id}/folder", 
                json={"name": folder_name}
            )
            if data:
                folder_id = data["id"]
                self.folder_cache[folder_name] = folder_id
                return folder_id
        
        logger.error(f" Cannot ensure folder: {folder_name}")
        return None
    
    def ensure_list(self, folder_id: str, list_name: str) -> Optional[str]:
        """
        Get or create list in folder.
        
        Args:
            folder_id: ID of parent folder
            list_name: Name of list
            
        Returns:
            List ID or None on failure
        """
        cache_key = f"{folder_id}:{list_name}"
        if cache_key in self.list_cache:
            return self.list_cache[cache_key]
        
        # Get existing lists
        lists = self.client.get_lists_in_folder(folder_id)
        for lst in lists:
            if lst["name"].strip().lower() == list_name.strip().lower():
                list_id = lst["id"]
                self.list_cache[cache_key] = list_id
                logger.debug(f" Found existing list: {list_name}")
                return list_id
        
        # Create if not exists and allowed
        if ConfigManager.get(self.config, 'clickup.import.create_missing_lists', True):
            logger.info(f" Creating list: {list_name}")
            data = self.client.api_call(
                "POST", 
                f"/folder/{folder_id}/list", 
                json={"name": list_name}
            )
            if data:
                list_id = data["id"]
                self.list_cache[cache_key] = list_id
                return list_id
        
        logger.error(f" Cannot ensure list: {list_name}")
        return None
    
    def get_folder_id(self, folder_name: str) -> Optional[str]:
        """
        Get folder ID by name.
        
        Args:
            folder_name: Name of folder
            
        Returns:
            Folder ID or None if not found
        """
        if folder_name in self.folder_cache:
            return self.folder_cache[folder_name]
        
        folders = self.client.get_folders()
        for folder in folders:
            if folder["name"].strip().lower() == folder_name.strip().lower():
                folder_id = folder["id"]
                self.folder_cache[folder_name] = folder_id
                return folder_id
        
        return None
    
    def get_list_id(self, folder_id: str, list_name: str) -> Optional[str]:
        """
        Get list ID by name within a folder.
        
        Args:
            folder_id: ID of parent folder
            list_name: Name of list
            
        Returns:
            List ID or None if not found
        """
        cache_key = f"{folder_id}:{list_name}"
        if cache_key in self.list_cache:
            return self.list_cache[cache_key]
        
        lists = self.client.get_lists_in_folder(folder_id)
        for lst in lists:
            if lst["name"].strip().lower() == list_name.strip().lower():
                list_id = lst["id"]
                self.list_cache[cache_key] = list_id
                return list_id
        
        return None
    
    def list_all_folders(self) -> list:
        """
        Get all folders with their lists.
        
        Returns:
            List of dicts with folder and list information
        """
        result = []
        folders = self.client.get_folders()
        
        for folder in folders:
            folder_info = {
                'id': folder['id'],
                'name': folder['name'],
                'lists': []
            }
            
            lists = self.client.get_lists_in_folder(folder['id'])
            for lst in lists:
                folder_info['lists'].append({
                    'id': lst['id'],
                    'name': lst['name']
                })
            
            result.append(folder_info)
        
        return result
