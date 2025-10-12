"""CSV parser for task data"""

import pandas as pd
import logging
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class CSVParser:
    """Parse CSV files containing task data."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize CSV parser.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
    
    def parse(self, csv_path: str) -> List[Dict[str, Any]]:
        """
        Parse CSV file into task dictionaries.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            List of task dictionaries
        """
        logger.info(f" Parsing CSV: {csv_path}")
        
        csv_file = Path(csv_path)
        if not csv_file.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        df = pd.read_csv(csv_path)
        tasks = []
        
        for _, row in df.iterrows():
            task = {
                'folder': str(row.get('Folder', '')).strip(),
                'list': str(row.get('List', '')).strip(),
                'task_name': str(row.get('Task Name', '')).strip(),
                'description': str(row.get('Description', '')).strip(),
                'status': str(row.get('Status', '')).strip(),
                'priority': str(row.get('Priority', '')).strip(),
                'tags': str(row.get('Tags', '')).strip(),
                'parent_task': (
                    str(row.get('Parent Task', '')).strip() 
                    if pd.notna(row.get('Parent Task')) 
                    else None
                ),
            }
            
            # Only add tasks with required fields
            if task['folder'] and task['list'] and task['task_name']:
                tasks.append(task)
            else:
                logger.warning(f"  Skipping incomplete task: {task}")
        
        logger.info(f" Parsed {len(tasks)} tasks from CSV")
        return tasks
    
    def validate(self, csv_path: str) -> bool:
        """
        Validate CSV file structure.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            True if valid
        """
        required_columns = ['Folder', 'List', 'Task Name']
        optional_columns = ['Description', 'Status', 'Priority', 'Tags', 'Parent Task']
        
        try:
            df = pd.read_csv(csv_path)
            
            # Check for required columns
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                logger.error(f" Missing required columns: {missing_columns}")
                return False
            
            # Check for empty required fields
            for col in required_columns:
                if df[col].isna().any() or (df[col] == '').any():
                    logger.warning(f"  Column '{col}' has empty values")
            
            logger.info(" CSV structure is valid")
            return True
            
        except Exception as e:
            logger.error(f" CSV validation failed: {e}")
            return False
    
    def to_csv(self, tasks: List[Dict[str, Any]], output_path: str) -> None:
        """
        Write tasks to CSV file.
        
        Args:
            tasks: List of task dictionaries
            output_path: Path to output CSV file
        """
        df = pd.DataFrame(tasks)
        
        # Rename columns to match standard format
        column_mapping = {
            'folder': 'Folder',
            'list': 'List',
            'task_name': 'Task Name',
            'description': 'Description',
            'status': 'Status',
            'priority': 'Priority',
            'tags': 'Tags',
            'parent_task': 'Parent Task'
        }
        
        df = df.rename(columns=column_mapping)
        
        # Ensure column order
        standard_columns = [
            'Folder', 'List', 'Task Name', 'Description', 
            'Status', 'Priority', 'Tags', 'Parent Task'
        ]
        existing_columns = [col for col in standard_columns if col in df.columns]
        df = df[existing_columns]
        
        output_file = Path(output_path)
        output_file.parent.mkdir(exist_ok=True, parents=True)
        df.to_csv(output_file, index=False)
        
        logger.info(f" Wrote {len(tasks)} tasks to CSV: {output_path}")
