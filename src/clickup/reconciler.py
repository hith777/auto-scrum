"""Reconcile and fix missing ClickUp tasks"""

import pandas as pd
import logging
from typing import Tuple, Optional
from pathlib import Path

from .client import ClickUpClient
from .folder_manager import FolderManager
from .task_manager import TaskManager

logger = logging.getLogger(__name__)


class TaskReconciler:
    """Fix missing tasks identified by verification."""
    
    def __init__(
        self, 
        client: ClickUpClient, 
        folder_manager: FolderManager,
        task_manager: TaskManager
    ):
        """
        Initialize task reconciler.
        
        Args:
            client: ClickUp client instance
            folder_manager: Folder manager instance
            task_manager: Task manager instance
        """
        self.client = client
        self.folder_manager = folder_manager
        self.task_manager = task_manager
        self.config = client.config
    
    def reconcile_missing(
        self, 
        verification_report_path: str, 
        single_task: Optional[str] = None
    ) -> Tuple[int, int, int]:
        """
        Create missing tasks from verification report.
        
        Args:
            verification_report_path: Path to verification report CSV
            single_task: Optional specific task name to reconcile
            
        Returns:
            Tuple of (created, skipped, failed) counts
        """
        logger.info(" Starting reconciliation...")
        
        # Load verification report
        report_path = Path(verification_report_path)
        if not report_path.exists():
            logger.error(f" Verification report not found: {verification_report_path}")
            return 0, 0, 0
        
        report = pd.read_csv(report_path)
        
        # Filter for missing tasks
        missing = report[report["Status"].str.contains("Missing", na=False)]
        
        if single_task:
            missing = missing[missing["Task Name"].str.strip() == single_task.strip()]
            logger.info(f" Single-task mode: {single_task}")
        
        logger.info(f"Found {len(missing)} missing tasks to create")
        
        if len(missing) == 0:
            logger.info(" No missing tasks found!")
            return 0, 0, 0
        
        # Create missing tasks
        created = 0
        skipped = 0
        failed = 0
        
        for _, row in missing.iterrows():
            folder = str(row["Folder"]).strip()
            list_name = str(row["List"]).strip()
            task_name = str(row["Task Name"]).strip()
            
            # Ensure folder and list exist
            folder_id = self.folder_manager.ensure_folder(folder)
            if not folder_id:
                logger.error(f" Failed to ensure folder: {folder}")
                failed += 1
                continue
            
            list_id = self.folder_manager.ensure_list(folder_id, list_name)
            if not list_id:
                logger.error(f" Failed to ensure list: {list_name}")
                failed += 1
                continue
            
            # Check if task already exists
            existing = self.task_manager.get_existing_tasks(list_id)
            if task_name in existing:
                logger.info(f" Already exists: {task_name}")
                skipped += 1
                continue
            
            # Create task with minimal data
            task_data = {
                'task_name': task_name,
                'description': f'Auto-created during reconciliation for {folder}/{list_name}',
                'status': 'to do',
                'priority': 'Medium',
                'tags': 'reconciled',
            }
            
            task_id = self.task_manager.create_task(list_id, task_data)
            if task_id:
                logger.info(f" Created: {folder}/{list_name}/{task_name}")
                created += 1
            else:
                logger.error(f" Failed: {folder}/{list_name}/{task_name}")
                failed += 1
        
        logger.info("\n Reconciliation Summary:")
        logger.info(f" Created: {created}")
        logger.info(f" Skipped: {skipped}")
        logger.info(f" Failed: {failed}")
        
        return created, skipped, failed
    
    def reconcile_from_source(
        self, 
        source_file: str,
        skip_existing: bool = True
    ) -> Tuple[int, int, int]:
        """
        Reconcile directly from source file without verification report.
        
        Args:
            source_file: Path to source file
            skip_existing: Skip tasks that already exist
            
        Returns:
            Tuple of (created, skipped, failed) counts
        """
        logger.info(f" Reconciling from source: {source_file}")
        
        # Load tasks from source
        from ..parsers.csv_parser import CSVParser
        from ..parsers.json_parser import JSONParser
        from ..parsers.markdown_parser import MarkdownParser
        
        source_path = Path(source_file)
        
        if source_path.suffix == '.csv':
            parser = CSVParser(self.config)
            tasks = parser.parse(source_file)
        elif source_path.suffix == '.json':
            parser = JSONParser(self.config)
            tasks = parser.parse(source_file)
        else:
            parser = MarkdownParser(self.config)
            tasks = parser.parse_file(source_file)
        
        if not tasks:
            logger.warning(" No tasks found in source file")
            return 0, 0, 0
        
        logger.info(f"Found {len(tasks)} tasks in source file")
        
        # Import tasks
        if skip_existing:
            logger.info("⏭  Skip mode enabled: Existing tasks will be skipped")
        
        created, failed = self.task_manager.import_tasks(tasks)
        skipped = len(tasks) - created - failed
        
        return created, skipped, failed
    
    def delete_unexpected(self, verification_report_path: str) -> Tuple[int, int]:
        """
        Delete unexpected tasks identified in verification report.
        
        Args:
            verification_report_path: Path to verification report CSV
            
        Returns:
            Tuple of (deleted, failed) counts
        """
        logger.warning("  Starting deletion of unexpected tasks...")
        logger.warning("  This operation cannot be undone!")
        
        report_path = Path(verification_report_path)
        if not report_path.exists():
            logger.error(f" Verification report not found: {verification_report_path}")
            return 0, 0
        
        report = pd.read_csv(report_path)
        
        # Filter for unexpected tasks
        unexpected = report[report["Status"].str.contains("Unexpected", na=False)]
        
        if len(unexpected) == 0:
            logger.info(" No unexpected tasks found!")
            return 0, 0
        
        logger.warning(f"Found {len(unexpected)} unexpected tasks to delete")
        
        deleted = 0
        failed = 0
        
        for _, row in unexpected.iterrows():
            folder = str(row["Folder"]).strip()
            list_name = str(row["List"]).strip()
            task_name = str(row["Task Name"]).strip()
            
            # Find task ID
            folder_id = self.folder_manager.get_folder_id(folder)
            if not folder_id:
                logger.warning(f"  Folder not found: {folder}")
                failed += 1
                continue
            
            list_id = self.folder_manager.get_list_id(folder_id, list_name)
            if not list_id:
                logger.warning(f"  List not found: {list_name}")
                failed += 1
                continue
            
            existing = self.task_manager.get_existing_tasks(list_id)
            task_id = existing.get(task_name)
            
            if not task_id:
                logger.warning(f"  Task not found: {task_name}")
                failed += 1
                continue
            
            # Delete task
            if self.task_manager.delete_task(task_id):
                logger.info(f"  Deleted: {folder}/{list_name}/{task_name}")
                deleted += 1
            else:
                logger.error(f" Failed to delete: {task_name}")
                failed += 1
        
        logger.info("\n Deletion Summary:")
        logger.info(f"  Deleted: {deleted}")
        logger.info(f" Failed: {failed}")
        
        return deleted, failed
