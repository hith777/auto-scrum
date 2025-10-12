"""Document processor using LLM for intelligent task extraction"""

import json
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

from .client import LLMClient
from .prompts import PromptTemplates

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Process documents (PRD, FRD, TDD) using LLM to extract structured tasks.
    """
    
    def __init__(self, config: Dict[str, Any], llm_client: Optional[LLMClient] = None):
        """
        Initialize document processor.
        
        Args:
            config: Configuration dictionary
            llm_client: Optional LLM client instance
        """
        self.config = config
        self.llm_client = llm_client or LLMClient(config)
        self.enabled = config.get('llm', {}).get('enabled', True)
    
    def process_document(self, doc_path: str, doc_type: str = "PRD") -> Dict[str, Any]:
        """
        Process a document and extract structured task information.
        
        Args:
            doc_path: Path to document file
            doc_type: Type of document (PRD, FRD, TDD)
            
        Returns:
            Structured dictionary with folders, lists, and tasks
        """
        logger.info(f" Processing {doc_type}: {doc_path}")
        
        # Read document content
        content = self._read_document(doc_path)
        
        if not self.enabled:
            logger.warning(" LLM processing disabled, using basic parser")
            return self._fallback_parsing(content)
        
        # Use LLM to analyze document
        try:
            result = self._llm_analyze_document(doc_type, content)
            logger.info(f" Extracted {self._count_tasks(result)} tasks from document")
            return result
        except Exception as e:
            logger.error(f" LLM processing failed: {e}")
            logger.info(" Falling back to basic parser")
            return self._fallback_parsing(content)
    
    def _read_document(self, doc_path: str) -> str:
        """Read document content from file."""
        path = Path(doc_path)
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {doc_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _llm_analyze_document(self, doc_type: str, content: str) -> Dict[str, Any]:
        """
        Use LLM to analyze document and extract tasks.
        
        Args:
            doc_type: Type of document
            content: Document content
            
        Returns:
            Structured task data
        """
        prompts = PromptTemplates.format_document_analysis(doc_type, content)
        
        response = self.llm_client.complete(
            prompt=prompts['user'],
            system_prompt=prompts['system']
        )
        
        # Parse JSON response
        try:
            result = json.loads(response)
            return result
        except json.JSONDecodeError as e:
            logger.error(f" Failed to parse LLM response as JSON: {e}")
            logger.debug(f"Raw response: {response[:500]}")
            raise
    
    def enrich_task(self, task_name: str, description: str, context: str = "") -> str:
        """
        Enrich a task description with more details.
        
        Args:
            task_name: Name of the task
            description: Current description
            context: Additional context
            
        Returns:
            Enhanced description
        """
        if not self.enabled:
            return description
        
        try:
            prompt = PromptTemplates.format_task_enrichment(task_name, description, context)
            enhanced = self.llm_client.complete(prompt)
            logger.debug(f" Enriched task: {task_name}")
            return enhanced
        except Exception as e:
            logger.warning(f" Task enrichment failed: {e}")
            return description
    
    def break_down_task(self, task_name: str, description: str, context: str = "") -> List[Dict[str, str]]:
        """
        Break down a task into subtasks.
        
        Args:
            task_name: Name of the task
            description: Task description
            context: Additional context
            
        Returns:
            List of subtask dictionaries
        """
        if not self.enabled:
            return []
        
        try:
            prompt = PromptTemplates.format_task_breakdown(task_name, description, context)
            response = self.llm_client.complete(prompt)
            subtasks = json.loads(response)
            logger.debug(f" Broke down task '{task_name}' into {len(subtasks)} subtasks")
            return subtasks
        except Exception as e:
            logger.warning(f" Task breakdown failed: {e}")
            return []
    
    def analyze_dependencies(self, tasks: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """
        Analyze dependencies between tasks.
        
        Args:
            tasks: List of task dictionaries
            
        Returns:
            Dict mapping task names to dependency lists
        """
        if not self.enabled:
            return {}
        
        try:
            # Format tasks for analysis
            task_summary = "\n".join([
                f"- {task.get('name', 'Unnamed')}: {task.get('description', '')[:100]}"
                for task in tasks
            ])
            
            prompt = PromptTemplates.format_dependency_analysis(task_summary)
            response = self.llm_client.complete(prompt)
            dependencies = json.loads(response)
            logger.debug(f" Analyzed dependencies for {len(tasks)} tasks")
            return dependencies
        except Exception as e:
            logger.warning(f" Dependency analysis failed: {e}")
            return {}
    
    def assess_priority(self, task_name: str, description: str, context: str = "") -> Dict[str, str]:
        """
        Assess task priority using LLM.
        
        Args:
            task_name: Name of the task
            description: Task description
            context: Project context
            
        Returns:
            Dict with priority and reasoning
        """
        if not self.enabled:
            return {"priority": "Medium", "reasoning": "Default priority"}
        
        try:
            prompt = PromptTemplates.format_priority_assessment(task_name, description, context)
            response = self.llm_client.complete(prompt)
            assessment = json.loads(response)
            logger.debug(f" Assessed priority for: {task_name}")
            return assessment
        except Exception as e:
            logger.warning(f" Priority assessment failed: {e}")
            return {"priority": "Medium", "reasoning": "Assessment failed"}
    
    def _fallback_parsing(self, content: str) -> Dict[str, Any]:
        """
        Basic fallback parsing when LLM is unavailable.
        
        Args:
            content: Document content
            
        Returns:
            Basic structured data
        """
        from ..parsers.markdown_parser import MarkdownParser
        
        parser = MarkdownParser(self.config)
        result = parser.parse(content)
        # If parse returns a list, wrap it in the expected dict structure
        if isinstance(result, list):
            return {"folders": [{"name": "Default", "lists": [{"name": "Tasks", "tasks": result}]}]}
        return result
    
    def _count_tasks(self, result: Dict[str, Any]) -> int:
        """Count total tasks in result."""
        count = 0
        for folder in result.get('folders', []):
            for list_item in folder.get('lists', []):
                count += len(list_item.get('tasks', []))
        return count
    
    def convert_to_clickup_format(self, llm_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Convert LLM result to ClickUp import format.
        
        Args:
            llm_result: Result from LLM document analysis
            
        Returns:
            List of task dictionaries in ClickUp format
        """
        tasks = []
        
        for folder in llm_result.get('folders', []):
            folder_name = folder.get('name', 'Uncategorized')
            
            for list_item in folder.get('lists', []):
                list_name = list_item.get('name', 'Tasks')
                
                for task in list_item.get('tasks', []):
                    task_dict = {
                        'folder': folder_name,
                        'list': list_name,
                        'task_name': task.get('name', 'Unnamed Task'),
                        'description': task.get('description', ''),
                        'priority': task.get('priority', 'Medium'),
                        'tags': ','.join(task.get('tags', [])),
                        'status': 'to do',
                        'parent_task': None
                    }
                    tasks.append(task_dict)
                    
                    # Add subtasks
                    for subtask in task.get('subtasks', []):
                        subtask_dict = {
                            'folder': folder_name,
                            'list': list_name,
                            'task_name': subtask.get('name', 'Unnamed Subtask'),
                            'description': subtask.get('description', ''),
                            'priority': task.get('priority', 'Medium'),
                            'tags': ','.join(task.get('tags', [])),
                            'status': 'to do',
                            'parent_task': task.get('name')
                        }
                        tasks.append(subtask_dict)
        
        return tasks
