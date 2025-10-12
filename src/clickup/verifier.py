"""Task verification for ClickUp imports"""

import pandas as pd
import logging
from typing import Dict, List, DefaultDict
from collections import defaultdict
from pathlib import Path

from .client import ClickUpClient
from .folder_manager import FolderManager

logger = logging.getLogger(__name__)


class TaskVerifier:
    """Verify imported tasks match source data."""

    def __init__(self, client: ClickUpClient, folder_manager: FolderManager):
        """
        Initialize task verifier.

        Args:
            client: ClickUp client instance
            folder_manager: Folder manager instance
        """
        self.client = client
        self.folder_manager = folder_manager
        self.config = client.config

    def verify_import(self, source_file: str) -> pd.DataFrame:
        """
        Verify import against source file.

        Args:
            source_file: Path to source file (CSV, JSON, or document)

        Returns:
            DataFrame with verification results
        """
        logger.info(f" Verifying import from: {source_file}")

        # Load expected tasks
        expected = self._load_expected(source_file)

        # Load actual tasks from ClickUp
        actual = self._load_actual_from_clickup()

        # Compare
        report = self._compare(expected, actual)

        return report

    def _load_expected(self, source_file: str) -> Dict[str, Dict[str, List[str]]]:
        """
        Load expected tasks from source.

        Args:
            source_file: Path to source file

        Returns:
            Nested dict: {folder: {list: [tasks]}}
        """
        source_path = Path(source_file)

        if source_path.suffix == ".csv":
            df = pd.read_csv(source_file)
            expected: Dict[str, Dict[str, List[str]]] = defaultdict(lambda: defaultdict(list))
            for _, row in df.iterrows():
                folder = str(row.get("Folder", "")).strip()
                list_name = str(row.get("List", "")).strip()
                task_name = str(row.get("Task Name", "")).strip()
                if folder and list_name and task_name:
                    expected[folder][list_name].append(task_name)
            return dict(expected)

        elif source_path.suffix == ".json":
            # Load via parsers
            from ..parsers.json_parser import JSONParser

            json_parser = JSONParser(self.config)
            tasks = json_parser.parse(source_file)
        else:
            # Assume markdown/text document
            from ..parsers.markdown_parser import MarkdownParser

            md_parser = MarkdownParser(self.config)
            tasks = md_parser.parse_file(source_file)

        # Convert to expected format
        expected_mapping: DefaultDict[str, DefaultDict[str, List[str]]] = defaultdict(
            lambda: defaultdict(list)
        )
        for task in tasks:
            folder = task.get("folder", "")
            list_name = task.get("list", "")
            task_name = task.get("task_name", "")
            if folder and list_name and task_name:
                expected_mapping[folder][list_name].append(task_name)

        return dict(expected_mapping)

    def _load_actual_from_clickup(self) -> Dict[str, Dict[str, List[str]]]:
        """
        Load actual tasks from ClickUp.

        Returns:
            Nested dict: {folder: {list: [tasks]}}
        """
        actual: DefaultDict[str, DefaultDict[str, List[str]]] = defaultdict(
            lambda: defaultdict(list)
        )

        folders = self.client.get_folders()

        for folder in folders:
            folder_name = folder["name"]
            folder_id = folder["id"]

            lists = self.client.get_lists_in_folder(folder_id)

            for lst in lists:
                list_name = lst["name"]
                list_id = lst["id"]

                tasks = self.client.get_tasks_in_list(list_id, archived=False)

                for task in tasks:
                    actual[folder_name][list_name].append(task["name"])

        return dict(actual)

    def _compare(
        self, expected: Dict[str, Dict[str, List[str]]], actual: Dict[str, Dict[str, List[str]]]
    ) -> pd.DataFrame:
        """
        Compare expected vs actual tasks.

        Args:
            expected: Expected tasks structure
            actual: Actual tasks structure

        Returns:
            DataFrame with comparison results
        """
        rows = []

        for folder, lists in expected.items():
            for list_name, exp_tasks in lists.items():
                act_tasks = actual.get(folder, {}).get(list_name, [])

                for task in exp_tasks:
                    rows.append(
                        {
                            "Folder": folder,
                            "List": list_name,
                            "Task Name": task,
                            "In Source": True,
                            "In ClickUp": task in act_tasks,
                            "Status": " Match" if task in act_tasks else " Missing",
                        }
                    )

                # Find unexpected tasks
                for task in act_tasks:
                    if task not in exp_tasks:
                        rows.append(
                            {
                                "Folder": folder,
                                "List": list_name,
                                "Task Name": task,
                                "In Source": False,
                                "In ClickUp": True,
                                "Status": " Unexpected",
                            }
                        )

        # Check for tasks in actual but not in expected folders/lists
        for folder, lists in actual.items():
            if folder not in expected:
                for list_name, act_tasks in lists.items():
                    for task in act_tasks:
                        rows.append(
                            {
                                "Folder": folder,
                                "List": list_name,
                                "Task Name": task,
                                "In Source": False,
                                "In ClickUp": True,
                                "Status": " Unexpected",
                            }
                        )

        return pd.DataFrame(rows)

    def diff_csvs(self, csv1: str, csv2: str) -> pd.DataFrame:
        """
        Compare two CSV files.

        Args:
            csv1: Path to first CSV
            csv2: Path to second CSV

        Returns:
            DataFrame with differences
        """
        df1 = pd.read_csv(csv1)
        df2 = pd.read_csv(csv2)

        # Create sets of task identifiers
        tasks1 = set(df1.apply(lambda r: f"{r['Folder']}|{r['List']}|{r['Task Name']}", axis=1))
        tasks2 = set(df2.apply(lambda r: f"{r['Folder']}|{r['List']}|{r['Task Name']}", axis=1))

        # Find differences
        only_in_1 = tasks1 - tasks2
        only_in_2 = tasks2 - tasks1
        common = tasks1 & tasks2

        rows = []
        for task_id in only_in_1:
            folder, list_name, task_name = task_id.split("|")
            rows.append(
                {
                    "Folder": folder,
                    "List": list_name,
                    "Task Name": task_name,
                    "Status": f"Only in {Path(csv1).name}",
                }
            )

        for task_id in only_in_2:
            folder, list_name, task_name = task_id.split("|")
            rows.append(
                {
                    "Folder": folder,
                    "List": list_name,
                    "Task Name": task_name,
                    "Status": f"Only in {Path(csv2).name}",
                }
            )

        logger.info(
            f" Common: {len(common)}, "
            f"Only in {Path(csv1).name}: {len(only_in_1)}, "
            f"Only in {Path(csv2).name}: {len(only_in_2)}"
        )

        return pd.DataFrame(rows)

    def generate_report(self, report: pd.DataFrame, output_path: str) -> None:
        """
        Generate and save verification report.

        Args:
            report: Verification report DataFrame
            output_path: Path to save report
        """
        report_file = Path(output_path)
        report_file.parent.mkdir(exist_ok=True, parents=True)
        report.to_csv(report_file, index=False)

        logger.info(f" Verification report saved: {output_path}")

        # Summary
        total = len(report)
        matches = (report["Status"] == " Match").sum()
        missing = (report["Status"] == " Missing").sum()
        unexpected = (report["Status"] == " Unexpected").sum()

        logger.info(" Verification Summary:")
        logger.info(f" Matches: {matches}/{total}")
        logger.info(f" Missing: {missing}/{total}")
        logger.info(f" Unexpected: {unexpected}/{total}")
