"""Prompt templates for LLM document processing"""

from typing import Dict, Any


class PromptTemplates:
    """Collection of prompt templates for document processing."""
    
    DOCUMENT_ANALYSIS_SYSTEM = """You are an expert technical project manager and analyst. 
Your job is to analyze technical documents (PRDs, FRDs, TDDs) and extract structured task information.

You excel at:
- Identifying project phases, features, and tasks
- Determining task dependencies and hierarchy
- Assessing task priorities and effort
- Breaking down complex work into actionable items
- Identifying acceptance criteria and requirements"""
    
    DOCUMENT_TO_TASKS = """Analyze the following document and extract all tasks, features, and work items.

Document Type: {doc_type}
Content:
{content}

Please provide a structured JSON response with the following format:
{{
  "document_summary": "Brief overview of the document",
  "project_metadata": {{
    "project_name": "Name of the project",
    "phase": "Current phase (e.g., Planning, Development, Testing)",
    "priority": "Overall priority (Urgent/High/Medium/Low)"
  }},
  "folders": [
    {{
      "name": "Folder/Category name",
      "description": "What this category encompasses",
      "lists": [
        {{
          "name": "List/Feature name",
          "description": "What this list/feature covers",
          "tasks": [
            {{
              "name": "Task name",
              "description": "Detailed description with acceptance criteria",
              "priority": "Urgent/High/Medium/Low",
              "estimated_effort": "Story points or hours estimate",
              "tags": ["tag1", "tag2"],
              "dependencies": ["Other task names this depends on"],
              "subtasks": [
                {{
                  "name": "Subtask name",
                  "description": "Subtask description"
                }}
              ]
            }}
          ]
        }}
      ]
    }}
  ]
}}

Guidelines:
1. Organize tasks hierarchically (Folders → Lists → Tasks → Subtasks)
2. Extract clear, actionable task names
3. Include comprehensive descriptions with acceptance criteria
4. Identify priorities based on context and keywords
5. Estimate effort when possible
6. Tag tasks with relevant categories (backend, frontend, database, testing, etc.)
7. Identify dependencies between tasks
8. Break down complex items into subtasks

Return ONLY valid JSON, no additional text."""
    
    TASK_ENRICHMENT = """Enhance the following task with more detailed information suitable for a ClickUp ticket.

Task: {task_name}
Current Description: {description}
Context: {context}

Provide an enhanced task description that includes:
1. Clear objective and scope
2. Detailed acceptance criteria
3. Technical considerations
4. Potential risks or blockers
5. Dependencies on other tasks
6. Estimated effort and complexity

Return ONLY the enhanced description text, no additional formatting."""
    
    TASK_BREAKDOWN = """Break down the following high-level task into smaller, actionable subtasks.

Task: {task_name}
Description: {description}
Context: {context}

Provide 3-7 specific subtasks as a JSON array:
[
  {{
    "name": "Subtask name",
    "description": "What needs to be done",
    "estimated_effort": "Effort estimate"
  }}
]

Guidelines:
- Each subtask should be completable in 1-4 hours
- Subtasks should be ordered logically
- Include setup, implementation, testing, and documentation as applicable

Return ONLY valid JSON array, no additional text."""
    
    DEPENDENCY_ANALYSIS = """Analyze the following list of tasks and identify dependencies between them.

Tasks:
{tasks}

Return a JSON object mapping task names to their dependencies:
{{
  "Task Name": ["Dependency 1", "Dependency 2"],
  ...
}}

Consider:
- Technical dependencies (Task A must complete before Task B can start)
- Resource dependencies (shared infrastructure, APIs, data)
- Logical workflow dependencies

Return ONLY valid JSON, no additional text."""
    
    PRIORITY_ASSESSMENT = """Assess the priority of the following task in the context of the project.

Task: {task_name}
Description: {description}
Project Context: {context}

Respond with a JSON object:
{{
  "priority": "Urgent/High/Medium/Low",
  "reasoning": "Brief explanation of why this priority was assigned",
  "impact": "What is the impact of this task",
  "urgency": "How time-sensitive is this task"
}}

Return ONLY valid JSON, no additional text."""
    
    @classmethod
    def format_document_analysis(cls, doc_type: str, content: str) -> Dict[str, str]:
        """
        Format prompt for document analysis.
        
        Args:
            doc_type: Type of document (PRD, FRD, TDD)
            content: Document content
            
        Returns:
            Dict with system and user prompts
        """
        return {
            "system": cls.DOCUMENT_ANALYSIS_SYSTEM,
            "user": cls.DOCUMENT_TO_TASKS.format(doc_type=doc_type, content=content)
        }
    
    @classmethod
    def format_task_enrichment(cls, task_name: str, description: str, context: str = "") -> str:
        """
        Format prompt for task enrichment.
        
        Args:
            task_name: Name of the task
            description: Current description
            context: Additional context
            
        Returns:
            Formatted prompt
        """
        return cls.TASK_ENRICHMENT.format(
            task_name=task_name,
            description=description,
            context=context or "No additional context provided"
        )
    
    @classmethod
    def format_task_breakdown(cls, task_name: str, description: str, context: str = "") -> str:
        """
        Format prompt for breaking down tasks.
        
        Args:
            task_name: Name of the task
            description: Task description
            context: Additional context
            
        Returns:
            Formatted prompt
        """
        return cls.TASK_BREAKDOWN.format(
            task_name=task_name,
            description=description,
            context=context or "No additional context provided"
        )
    
    @classmethod
    def format_dependency_analysis(cls, tasks: str) -> str:
        """
        Format prompt for dependency analysis.
        
        Args:
            tasks: String representation of tasks
            
        Returns:
            Formatted prompt
        """
        return cls.DEPENDENCY_ANALYSIS.format(tasks=tasks)
    
    @classmethod
    def format_priority_assessment(cls, task_name: str, description: str, context: str = "") -> str:
        """
        Format prompt for priority assessment.
        
        Args:
            task_name: Name of the task
            description: Task description
            context: Project context
            
        Returns:
            Formatted prompt
        """
        return cls.PRIORITY_ASSESSMENT.format(
            task_name=task_name,
            description=description,
            context=context or "No additional context provided"
        )
