"""Task management for ClickUp"""

import re
import logging
from typing import Dict, List, Any, Optional
from collections import defaultdict

from .client import ClickUpClient
from .folder_manager import FolderManager
from ..utils.config import ConfigManager

logger = logging.getLogger(__name__)


class TaskManager:
    """Manage ClickUp tasks - create, update, and organize."""
    
    PRIORITY_MAP = {
        "Urgent": 1,
        "High": 2,
        "Medium": 3,
        "Normal": 3,
        "Low": 4
    }
    
    PRIORITY_REVERSE_MAP = {
        1: "Urgent",
        2: "High",
        3: "Medium",
        4: "Low"
    }
    
    def __init__(self, client: ClickUpClient, folder_manager: FolderManager):
        """
        Initialize task manager.
        
        Args:
            client: ClickUp client instance
            folder_manager: Folder manager instance
        """
        self.client = client
        self.folder_manager = folder_manager
        self.config = client.config
    
    def create_task(
        self, 
        list_id: str, 
        task_data: Dict[str, Any], 
        parent_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Create a single task.
        
        Args:
            list_id: ID of list to create task in
            task_data: Dict with task properties
            parent_id: Optional parent task ID for subtasks
            
        Returns:
            Created task ID or None on failure
        """
        name = self.sanitize_task_name(task_data.get('task_name', ''))
        if not name:
            logger.warning(" Cannot create task with empty name")
            return None
        
        body = {
            "name": name,
            "description": task_data.get('description', ''),
            "status": (
                task_data.get('status') or 
                ConfigManager.get(self.config, 'clickup.import.default_status', 'to do')
            ).lower(),
        }
        
        # Add priority
        priority_str = task_data.get('priority') or ConfigManager.get(
            self.config, 'clickup.import.default_priority', 'Medium'
        )
        priority_val = self.PRIORITY_MAP.get(priority_str.title())
        if priority_val:
            body["priority"] = priority_val
        
        # Add tags
        tags = task_data.get('tags', '')
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(',') if t.strip()]
        if tags:
            body["tags"] = tags
        
        # Add parent if subtask
        if parent_id:
            body["parent"] = parent_id
        
        data = self.client.api_call("POST", f"/list/{list_id}/task", json=body)
        if data:
            task_id = data.get("id")
            logger.debug(f" Created task: {name} (ID: {task_id})")
            return task_id
        
        logger.error(f" Failed to create task: {name}")
        return None
    
    def update_task(
        self, 
        task_id: str, 
        updates: Dict[str, Any]
    ) -> bool:
        """
        Update an existing task.
        
        Args:
            task_id: Task ID to update
            updates: Dict of fields to update
            
        Returns:
            True if successful
        """
        data = self.client.api_call("PUT", f"/task/{task_id}", json=updates)
        if data:
            logger.debug(f" Updated task: {task_id}")
            return True
        logger.error(f" Failed to update task: {task_id}")
        return False
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get task details.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task dict or None
        """
        return self.client.api_call("GET", f"/task/{task_id}")
    
    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task.
        
        Args:
            task_id: Task ID to delete
            
        Returns:
            True if successful
        """
        data = self.client.api_call("DELETE", f"/task/{task_id}")
        if data is not None:
            logger.debug(f" Deleted task: {task_id}")
            return True
        logger.error(f" Failed to delete task: {task_id}")
        return False
    
    def get_existing_tasks(self, list_id: str) -> Dict[str, str]:
        """
        Get all existing tasks in a list.
        
        Args:
            list_id: List ID
            
        Returns:
            Dict mapping task names to task IDs
        """
        tasks = self.client.get_tasks_in_list(list_id)
        return {task["name"]: task["id"] for task in tasks}
    
    def import_tasks(
        self, 
        tasks_data: List[Dict[str, Any]], 
        batch_size: int = 50
    ) -> tuple:
        """
        Import multiple tasks with batching and hierarchy support.
        
        Args:
            tasks_data: List of task dicts
            batch_size: Number of tasks per batch
            
        Returns:
            Tuple of (success_count, failed_count)
        """
        # Group tasks by folder and list
        grouped = defaultdict(lambda: defaultdict(list))
        for task in tasks_data:
            grouped[task['folder']][task['list']].append(task)
        
        success_count = 0
        failed_count = 0
        batch_count = 0
        
        for folder_name, lists in grouped.items():
            logger.info(f"\n Processing folder: {folder_name}")
            
            folder_id = self.folder_manager.ensure_folder(folder_name)
            if not folder_id:
                logger.error(f" Failed to ensure folder: {folder_name}")
                failed_count += sum(len(tasks) for tasks in lists.values())
                continue
            
            for list_name, tasks in lists.items():
                logger.info(f"   Processing list: {list_name} ({len(tasks)} tasks)")
                
                list_id = self.folder_manager.ensure_list(folder_id, list_name)
                if not list_id:
                    logger.error(f" Failed to ensure list: {list_name}")
                    failed_count += len(tasks)
                    continue
                
                existing = self.get_existing_tasks(list_id)
                name_to_id = dict(existing)
                
                # First pass: parent tasks
                parents = [t for t in tasks if not t.get('parent_task')]
                for task in parents:
                    batch_count += 1
                    
                    task_name = task['task_name']
                    skip_duplicates = ConfigManager.get(
                        self.config, 'clickup.import.skip_duplicates', True
                    )
                    
                    if skip_duplicates and task_name in name_to_id:
                        logger.debug(f"⏭  Skipping duplicate: {task_name}")
                        success_count += 1
                        continue
                    
                    task_id = self.create_task(list_id, task)
                    if task_id:
                        name_to_id[task_name] = task_id
                        success_count += 1
                    else:
                        failed_count += 1
                    
                    # Batch break for rate limiting
                    if batch_count % batch_size == 0:
                        self.client.rate_limiter.log_stats()
                
                # Second pass: subtasks
                subtasks = [t for t in tasks if t.get('parent_task')]
                for task in subtasks:
                    batch_count += 1
                    
                    task_name = task['task_name']
                    parent_name = task['parent_task']
                    
                    skip_duplicates = ConfigManager.get(
                        self.config, 'clickup.import.skip_duplicates', True
                    )
                    
                    if skip_duplicates and task_name in name_to_id:
                        logger.debug(f"⏭  Skipping duplicate subtask: {task_name}")
                        success_count += 1
                        continue
                    
                    parent_id = name_to_id.get(parent_name)
                    if not parent_id:
                        logger.warning(f"  Parent not found, creating: {parent_name}")
                        parent_id = self.create_task(
                            list_id, 
                            {'task_name': parent_name, 'description': ''}
                        )
                        if parent_id:
                            name_to_id[parent_name] = parent_id
                    
                    if parent_id:
                        task_id = self.create_task(list_id, task, parent_id=parent_id)
                        if task_id:
                            name_to_id[task_name] = task_id
                            success_count += 1
                        else:
                            failed_count += 1
                    else:
                        logger.error(f" Cannot create subtask without parent: {task_name}")
                        failed_count += 1
                    
                    # Batch break
                    if batch_count % batch_size == 0:
                        self.client.rate_limiter.log_stats()
        
        self.client.rate_limiter.log_stats()
        return success_count, failed_count
    
    def preview_import(self, tasks_data: List[Dict[str, Any]]) -> None:
        """
        Preview what would be imported without making changes.
        
        Args:
            tasks_data: List of task dicts
        """
        grouped = defaultdict(lambda: defaultdict(list))
        for task in tasks_data:
            grouped[task['folder']][task['list']].append(task['task_name'])
        
        logger.info("\n Import Preview:")
        logger.info("="*60)
        
        total_tasks = 0
        for folder, lists in grouped.items():
            logger.info(f"\n {folder}")
            for list_name, task_names in lists.items():
                logger.info(f"   {list_name} ({len(task_names)} tasks)")
                for task_name in task_names[:3]:  # Show first 3
                    logger.info(f"    • {task_name}")
                if len(task_names) > 3:
                    logger.info(f"    ... and {len(task_names) - 3} more")
                total_tasks += len(task_names)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Total: {total_tasks} tasks across {len(grouped)} folders")
        logger.info(f"{'='*60}\n")
    
    @staticmethod
    def sanitize_task_name(name: str) -> str:
        """
        Sanitize task name for ClickUp API.
        
        Args:
            name: Raw task name
            
        Returns:
            Sanitized task name
        """
        cleaned = re.sub(r"[#/]", "-", name)
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned.strip()[:256]
    
    @staticmethod
    def priority_to_string(priority_val: Optional[int]) -> str:
        """
        Convert priority number to string.
        
        Args:
            priority_val: Priority value (1-4)
            
        Returns:
            Priority string
        """
        if priority_val is None:
            return "Medium"
        return TaskManager.PRIORITY_REVERSE_MAP.get(priority_val, "Medium")
