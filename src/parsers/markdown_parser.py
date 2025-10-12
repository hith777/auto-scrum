"""Markdown/text document parser for task extraction"""

import re
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from ..utils.config import ConfigManager

logger = logging.getLogger(__name__)


class MarkdownParser:
    """Parse markdown/text documents to extract tasks."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize markdown parser.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.header_mapping = ConfigManager.get(
            config, 'parsing.header_mapping',
            {'h1': 'folder', 'h2': 'list', 'h3': 'task', 'h4': 'subtask'}
        )
        self.priority_keywords = ConfigManager.get(
            config, 'parsing.priority_keywords', {}
        )
        self.task_markers = ConfigManager.get(
            config, 'parsing.task_markers',
            ['[ ]', '[x]', '- [ ]', '- [x]', 'TODO:', 'TASK:']
        )
    
    def parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Parse markdown file and extract tasks.
        
        Args:
            file_path: Path to markdown file
            
        Returns:
            List of task dictionaries
        """
        logger.info(f" Parsing markdown: {file_path}")
        
        doc_file = Path(file_path)
        if not doc_file.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        with open(doc_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return self.parse(content)
    
    def parse(self, content: str) -> List[Dict[str, Any]]:
        """
        Parse markdown content and extract tasks.
        
        Args:
            content: Markdown content
            
        Returns:
            List of task dictionaries
        """
        lines = content.split('\n')
        tasks = []
        
        current_folder = None
        current_list = None
        current_task = None
        current_description = []
        
        for line in lines:
            # Check for headers
            header_level, header_text = self._parse_header(line)
            
            if header_level:
                # Save previous task if exists
                if current_task:
                    tasks.append(self._finalize_task(
                        current_folder, current_list, current_task, current_description
                    ))
                    current_task = None
                    current_description = []
                
                # Determine what this header represents
                if header_level == 1:  # H1 = Folder
                    current_folder = header_text
                    current_list = None
                elif header_level == 2:  # H2 = List
                    current_list = header_text
                elif header_level == 3:  # H3 = Task
                    current_task = header_text
                elif header_level == 4:  # H4 = Subtask or detail
                    if current_task:
                        current_description.append(f"**{header_text}**")
                    else:
                        current_task = header_text
                
                continue
            
            # Check for task markers (checkboxes, TODO, etc.)
            task_match = self._parse_task_line(line)
            if task_match:
                # Save previous task if exists
                if current_task:
                    tasks.append(self._finalize_task(
                        current_folder, current_list, current_task, current_description
                    ))
                
                current_task = task_match['name']
                current_description = []
                
                # Check if it's a subtask
                indent_level = len(line) - len(line.lstrip())
                if indent_level > 2 and tasks:  # Likely a subtask
                    # Add as subtask to previous task
                    parent_task = tasks[-1]['task_name']
                    tasks.append(self._finalize_task(
                        current_folder, current_list, current_task, 
                        current_description, parent=parent_task
                    ))
                    current_task = None
                    current_description = []
                
                continue
            
            # Add to description if we have a current task
            if current_task and line.strip():
                current_description.append(line.strip())
        
        # Save last task
        if current_task:
            tasks.append(self._finalize_task(
                current_folder, current_list, current_task, current_description
            ))
        
        logger.info(f" Parsed {len(tasks)} tasks from document")
        return tasks
    
    def _parse_header(self, line: str) -> tuple:
        """
        Parse markdown header.
        
        Args:
            line: Line of text
            
        Returns:
            Tuple of (level, text) or (None, None)
        """
        match = re.match(r'^(#{1,6})\s+(.+)$', line.strip())
        if match:
            level = len(match.group(1))
            text = match.group(2).strip()
            return level, text
        return None, None
    
    def _parse_task_line(self, line: str) -> Optional[Dict[str, Any]]:
        """
        Parse a line that might be a task.
        
        Args:
            line: Line of text
            
        Returns:
            Dict with task info or None
        """
        line = line.strip()
        
        # Check for checkbox markers
        checkbox_pattern = r'^-?\s*\[([ xX])\]\s+(.+)$'
        match = re.match(checkbox_pattern, line)
        if match:
            completed = match.group(1).lower() == 'x'
            task_name = match.group(2).strip()
            return {
                'name': task_name,
                'status': 'complete' if completed else 'to do'
            }
        
        # Check for TODO/TASK markers
        todo_pattern = r'^(TODO|TASK):\s*(.+)$'
        match = re.match(todo_pattern, line, re.IGNORECASE)
        if match:
            task_name = match.group(2).strip()
            return {
                'name': task_name,
                'status': 'to do'
            }
        
        return None
    
    def _detect_priority(self, text: str) -> str:
        """
        Detect priority from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Priority string (Urgent/High/Medium/Low)
        """
        text_lower = text.lower()
        
        for priority, keywords in self.priority_keywords.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    return priority.title()
        
        return 'Medium'
    
    def _extract_tags(self, text: str) -> List[str]:
        """
        Extract tags from text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of tags
        """
        # Extract hashtags
        tags = re.findall(r'#(\w+)', text)
        
        # Extract words in brackets
        bracket_tags = re.findall(r'\[(\w+)\]', text)
        tags.extend(bracket_tags)
        
        return list(set(tags))
    
    def _finalize_task(
        self,
        folder: Optional[str],
        list_name: Optional[str],
        task_name: str,
        description_lines: List[str],
        parent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create final task dictionary.
        
        Args:
            folder: Folder name
            list_name: List name
            task_name: Task name
            description_lines: Lines of description
            parent: Parent task name for subtasks
            
        Returns:
            Task dictionary
        """
        description = '\n'.join(description_lines)
        full_text = f"{task_name} {description}"
        
        return {
            'folder': folder or 'General',
            'list': list_name or 'Tasks',
            'task_name': task_name,
            'description': description,
            'status': 'to do',
            'priority': self._detect_priority(full_text),
            'tags': ','.join(self._extract_tags(full_text)),
            'parent_task': parent
        }
    
    def to_markdown(self, tasks: List[Dict[str, Any]], output_path: str) -> None:
        """
        Convert tasks to markdown format.
        
        Args:
            tasks: List of task dictionaries
            output_path: Path to output markdown file
        """
        from collections import defaultdict
        
        # Group tasks
        grouped = defaultdict(lambda: defaultdict(list))
        for task in tasks:
            grouped[task['folder']][task['list']].append(task)
        
        lines = []
        lines.append("# Project Tasks\n")
        
        for folder, lists in grouped.items():
            lines.append(f"# {folder}\n")
            
            for list_name, task_list in lists.items():
                lines.append(f"## {list_name}\n")
                
                for task in task_list:
                    if not task.get('parent_task'):  # Only parent tasks
                        status_marker = '[x]' if task.get('status') == 'complete' else '[ ]'
                        lines.append(f"### {task['task_name']}\n")
                        
                        if task.get('priority'):
                            lines.append(f"**Priority:** {task['priority']}\n")
                        
                        if task.get('description'):
                            lines.append(f"{task['description']}\n")
                        
                        # Add subtasks
                        subtasks = [t for t in task_list if t.get('parent_task') == task['task_name']]
                        if subtasks:
                            lines.append("\n**Subtasks:**\n")
                            for subtask in subtasks:
                                sub_marker = '[x]' if subtask.get('status') == 'complete' else '[ ]'
                                lines.append(f"- {sub_marker} {subtask['task_name']}\n")
                        
                        lines.append("\n")
        
        output_file = Path(output_path)
        output_file.parent.mkdir(exist_ok=True, parents=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        logger.info(f" Wrote {len(tasks)} tasks to markdown: {output_path}")
