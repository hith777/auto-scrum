"""JSON parser for task data"""

import json
import logging
from typing import List, Dict, Any, DefaultDict
from pathlib import Path

logger = logging.getLogger(__name__)


class JSONParser:
    """Parse JSON files containing task data."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize JSON parser.

        Args:
            config: Configuration dictionary
        """
        self.config = config

    def parse(self, json_path: str) -> List[Dict[str, Any]]:
        """
        Parse JSON file into task dictionaries.

        Args:
            json_path: Path to JSON file

        Returns:
            List of task dictionaries
        """
        logger.info(f" Parsing JSON: {json_path}")

        json_file = Path(json_path)
        if not json_file.exists():
            raise FileNotFoundError(f"JSON file not found: {json_path}")

        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        tasks = []

        # Handle different JSON structures
        if isinstance(data, list):
            # Direct list of tasks
            tasks = self._parse_task_list(data)
        elif isinstance(data, dict):
            if "folders" in data:
                # Hierarchical structure
                tasks = self._parse_hierarchical(data)
            elif "tasks" in data:
                # Tasks list in dict
                tasks = self._parse_task_list(data["tasks"])
            else:
                logger.warning("  Unrecognized JSON structure")

        logger.info(f" Parsed {len(tasks)} tasks from JSON")
        return tasks

    def _parse_hierarchical(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse hierarchical JSON structure (folders → lists → tasks).

        Args:
            data: JSON data dict

        Returns:
            List of task dictionaries
        """
        tasks = []

        for folder in data.get("folders", []):
            folder_name = folder.get("name", "")

            for lst in folder.get("lists", []):
                list_name = lst.get("name", "")

                for task in lst.get("tasks", []):
                    task_dict = {
                        "folder": folder_name,
                        "list": list_name,
                        "task_name": task.get("name", ""),
                        "description": task.get("description", ""),
                        "status": task.get("status", ""),
                        "priority": task.get("priority", ""),
                        "tags": (
                            ",".join(task.get("tags", []))
                            if isinstance(task.get("tags"), list)
                            else task.get("tags", "")
                        ),
                        "parent_task": task.get("parent", None),
                    }
                    tasks.append(task_dict)

                    # Handle subtasks
                    for subtask in task.get("subtasks", []):
                        subtask_dict = {
                            "folder": folder_name,
                            "list": list_name,
                            "task_name": subtask.get("name", ""),
                            "description": subtask.get("description", ""),
                            "status": subtask.get("status", task.get("status", "")),
                            "priority": subtask.get("priority", task.get("priority", "")),
                            "tags": (
                                ",".join(subtask.get("tags", []))
                                if isinstance(subtask.get("tags"), list)
                                else subtask.get("tags", "")
                            ),
                            "parent_task": task.get("name"),
                        }
                        tasks.append(subtask_dict)

        return tasks

    def _parse_task_list(self, task_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parse flat list of tasks.

        Args:
            task_list: List of task dicts

        Returns:
            List of normalized task dictionaries
        """
        tasks = []

        for task in task_list:
            task_dict = {
                "folder": task.get("folder", ""),
                "list": task.get("list", ""),
                "task_name": task.get("name", task.get("task_name", "")),
                "description": task.get("description", ""),
                "status": task.get("status", ""),
                "priority": task.get("priority", ""),
                "tags": (
                    ",".join(task.get("tags", []))
                    if isinstance(task.get("tags"), list)
                    else task.get("tags", "")
                ),
                "parent_task": task.get("parent", task.get("parent_task", None)),
            }
            tasks.append(task_dict)

        return tasks

    def validate(self, json_path: str) -> bool:
        """
        Validate JSON file structure.

        Args:
            json_path: Path to JSON file

        Returns:
            True if valid
        """
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, list):
                for i, task in enumerate(data):
                    if not isinstance(task, dict):
                        logger.error(f" Task {i} is not a dictionary")
                        return False

                    if "name" not in task and "task_name" not in task:
                        logger.warning(f"  Task {i} missing 'name' field")

            elif isinstance(data, dict):
                if "folders" in data:
                    # Validate hierarchical structure
                    for folder in data.get("folders", []):
                        if "name" not in folder:
                            logger.warning("  Folder missing 'name' field")
                        if "lists" not in folder:
                            logger.warning(f"  Folder '{folder.get('name')}' missing 'lists' field")

            logger.info(" JSON structure is valid")
            return True

        except json.JSONDecodeError as e:
            logger.error(f" JSON parsing error: {e}")
            return False
        except Exception as e:
            logger.error(f" JSON validation failed: {e}")
            return False

    def to_json(
        self, tasks: List[Dict[str, Any]], output_path: str, hierarchical: bool = True
    ) -> None:
        """
        Write tasks to JSON file.

        Args:
            tasks: List of task dictionaries
            output_path: Path to output JSON file
            hierarchical: If True, use hierarchical structure; else flat list
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(exist_ok=True, parents=True)

        from typing import Any

        data: Any
        if hierarchical:
            data = self._tasks_to_hierarchical(tasks)
        else:
            data = tasks

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f" Wrote {len(tasks)} tasks to JSON: {output_path}")

    def _tasks_to_hierarchical(self, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Convert flat task list to hierarchical structure.

        Args:
            tasks: List of task dictionaries

        Returns:
            Hierarchical data structure
        """
        from collections import defaultdict

        folders_dict: DefaultDict[str, DefaultDict[str, List[Dict[str, Any]]]] = defaultdict(
            lambda: defaultdict(list)
        )

        for task in tasks:
            folder = task.get("folder", "Uncategorized")
            list_name = task.get("list", "Tasks")
            folders_dict[folder][list_name].append(task)

        folders: List[Dict[str, Any]] = []
        for folder_name, lists_dict in folders_dict.items():
            lists: List[Dict[str, Any]] = []
            for list_name, task_list in lists_dict.items():
                lists.append(
                    {
                        "name": list_name,
                        "tasks": [
                            {
                                "name": t["task_name"],
                                "description": t.get("description", ""),
                                "status": t.get("status", ""),
                                "priority": t.get("priority", ""),
                                "tags": t.get("tags", "").split(",") if t.get("tags") else [],
                                "parent": t.get("parent_task"),
                            }
                            for t in task_list
                        ],
                    }
                )
            folders.append({"name": folder_name, "lists": lists})

        return {"folders": folders}
