#!/usr/bin/env python3
"""
ClickUp Project Automation Toolkit
Main CLI entry point
"""

import argparse
import sys
from pathlib import Path

# Import modules
from src.clickup.client import ClickUpClient
from src.clickup.folder_manager import FolderManager
from src.clickup.task_manager import TaskManager
from src.clickup.verifier import TaskVerifier
from src.clickup.reconciler import TaskReconciler
from src.llm.client import LLMClient
from src.llm.document_processor import DocumentProcessor
from src.parsers.csv_parser import CSVParser
from src.parsers.json_parser import JSONParser
from src.parsers.markdown_parser import MarkdownParser
from src.utils.logger import setup_logger, get_logger
from src.utils.config import ConfigManager

# Setup logger
setup_logger('clickup_automation')
logger = get_logger('clickup_automation')


def command_test(args, config):
    """Test API connection and configuration"""
    logger.info(" Testing ClickUp connection...")
    
    client = ClickUpClient(config)
    if client.test_connection():
        logger.info(" API Token valid")
        logger.info(" Workspace accessible")
        logger.info(f" Space: {config.get('space_name', 'Unknown')}")
        logger.info(" Ready to import!")
        return 0
    else:
        logger.error(" Connection test failed. Check your configuration.")
        return 1


def command_import(args, config):
    """Import tasks from document, CSV, or JSON"""
    logger.info(" Starting import process...")
    
    # Initialize components
    client = ClickUpClient(config)
    folder_manager = FolderManager(client)
    task_manager = TaskManager(client, folder_manager)
    
    # Determine source type and parse
    tasks_data = None
    
    if args.document:
        logger.info(f" Processing document: {args.document}")
        
        # Use LLM if enabled
        if config.get('llm', {}).get('enabled', True):
            try:
                llm_client = LLMClient(config)
                doc_processor = DocumentProcessor(config, llm_client)
                
                # Determine document type from filename
                doc_type = "PRD"
                if "frd" in args.document.lower():
                    doc_type = "FRD"
                elif "tdd" in args.document.lower() or "technical" in args.document.lower():
                    doc_type = "TDD"
                
                # Process with LLM
                llm_result = doc_processor.process_document(args.document, doc_type)
                tasks_data = doc_processor.convert_to_clickup_format(llm_result)
                
            except Exception as e:
                logger.warning(f" LLM processing failed: {e}")
                logger.info(" Falling back to basic parser")
                parser = MarkdownParser(config)
                tasks_data = parser.parse_file(args.document)
        else:
            parser = MarkdownParser(config)
            tasks_data = parser.parse_file(args.document)
    
    elif args.csv:
        logger.info(f" Loading CSV: {args.csv}")
        parser = CSVParser(config)
        tasks_data = parser.parse(args.csv)
    
    elif args.json:
        logger.info(f" Loading JSON: {args.json}")
        parser = JSONParser(config)
        tasks_data = parser.parse(args.json)
    
    else:
        logger.error(" No input source specified. Use --document, --csv, or --json")
        return 1
    
    if not tasks_data:
        logger.error(" No tasks found in input")
        return 1
    
    # Apply filters if specified
    if args.folder:
        tasks_data = [t for t in tasks_data if t.get('folder') == args.folder]
        logger.info(f" Filtered to folder: {args.folder}")
    
    if args.list:
        tasks_data = [t for t in tasks_data if t.get('list') == args.list]
        logger.info(f" Filtered to list: {args.list}")
    
    logger.info(f" Found {len(tasks_data)} tasks to import")
    
    # Dry run mode
    if args.dry_run:
        logger.info(" DRY RUN MODE - Preview only, no changes will be made")
        task_manager.preview_import(tasks_data)
        return 0
    
    # Execute import
    success_count, failed_count = task_manager.import_tasks(
        tasks_data,
        batch_size=args.batch_size
    )
    
    logger.info(" Import Summary:")
    logger.info(f" Created: {success_count}")
    logger.info(f" Failed: {failed_count}")
    
    # Auto-verify if requested
    if args.auto_verify:
        logger.info(" Running automatic verification...")
        return command_verify(args, config)
    
    return 0 if failed_count == 0 else 1


def command_verify(args, config):
    """Verify imported tasks against source"""
    logger.info(" Starting verification...")
    
    # Initialize components
    client = ClickUpClient(config)
    folder_manager = FolderManager(client)
    verifier = TaskVerifier(client, folder_manager)
    
    # Determine source
    source_file = args.csv or args.json or args.document
    if not source_file:
        logger.error(" No source file specified for verification")
        return 1
    
    # Run verification
    report = verifier.verify_import(source_file)
    
    # Save report
    report_path = Path("reports") / "verification_report.csv"
    verifier.generate_report(report, str(report_path))
    
    # Check results
    missing = (report["Status"].str.contains("Missing", na=False)).sum()
    unexpected = (report["Status"].str.contains("Unexpected", na=False)).sum()
    
    if missing > 0:
        logger.warning(f" {missing} tasks are missing. Run 'trueup' to fix.")
        return 2
    elif unexpected > 0:
        logger.warning(f" {unexpected} unexpected tasks found in ClickUp")
        return 2
    else:
        logger.info(" All tasks verified successfully!")
        return 0


def command_trueup(args, config):
    """Reconcile and create missing tasks"""
    logger.info(" Starting true-up process...")
    
    # Initialize components
    client = ClickUpClient(config)
    folder_manager = FolderManager(client)
    task_manager = TaskManager(client, folder_manager)
    reconciler = TaskReconciler(client, folder_manager, task_manager)
    
    # Use verification report if it exists
    report_path = Path("reports") / "verification_report.csv"
    
    if not report_path.exists():
        logger.info(" No verification report found, generating one...")
        source_file = args.csv or args.json or args.document
        if not source_file:
            logger.error(" No source file specified")
            return 1
        
        verifier = TaskVerifier(client, folder_manager)
        report = verifier.verify_import(source_file)
        verifier.generate_report(report, str(report_path))
    
    # Run reconciliation
    created, skipped, failed = reconciler.reconcile_missing(
        str(report_path),
        single_task=args.task
    )
    
    return 0 if failed == 0 else 1


def command_pipeline(args, config):
    """Run complete automation pipeline"""
    logger.info(" Starting complete automation pipeline...")
    
    # Step 1: Import
    logger.info("\n" + "="*60)
    logger.info("STEP 1/3: Import Tasks")
    logger.info("="*60)
    result = command_import(args, config)
    if result != 0:
        logger.error(" Import failed, stopping pipeline")
        return result
    
    # Step 2: Verify
    logger.info("\n" + "="*60)
    logger.info("STEP 2/3: Verify Import")
    logger.info("="*60)
    result = command_verify(args, config)
    
    # Step 3: True-up (even if verify found issues)
    logger.info("\n" + "="*60)
    logger.info("STEP 3/3: True-Up Missing Tasks")
    logger.info("="*60)
    trueup_result = command_trueup(args, config)
    
    # Final summary
    logger.info("\n" + "="*60)
    logger.info(" Pipeline Complete!")
    logger.info("="*60)
    
    return 0 if trueup_result == 0 else 1


def command_export(args, config):
    """Export current ClickUp state to CSV"""
    logger.info(" Exporting ClickUp tasks...")
    
    client = ClickUpClient(config)
    folder_manager = FolderManager(client)
    
    tasks = []
    folders = folder_manager.list_all_folders()
    
    for folder in folders:
        for lst in folder['lists']:
            list_tasks = client.get_tasks_in_list(lst['id'])
            for task in list_tasks:
                tasks.append({
                    'folder': folder['name'],
                    'list': lst['name'],
                    'task_name': task['name'],
                    'description': task.get('description', ''),
                    'status': task.get('status', {}).get('status', ''),
                    'priority': TaskManager.priority_to_string(task.get('priority')),
                    'tags': ','.join([t['name'] for t in task.get('tags', [])]),
                    'parent_task': ''
                })
    
    parser = CSVParser(config)
    parser.to_csv(tasks, args.output)
    
    logger.info(f" Exported {len(tasks)} tasks to {args.output}")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="ClickUp Project Automation Toolkit with LLM-powered document processing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test connection
  %(prog)s test
  
  # Import from document (with LLM processing)
  %(prog)s import --document prd.md
  
  # Import from CSV with verification
  %(prog)s import --csv tasks.csv --auto-verify
  
  # Run complete pipeline
  %(prog)s pipeline --document tdd.md
  
  # Verify import
  %(prog)s verify --csv tasks.csv
  
  # Fix missing tasks
  %(prog)s trueup
  
  # Export current state
  %(prog)s export --output backup.csv

For more information, see README.md
        """
    )
    
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to config file (default: config.yaml)"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Test API connection")
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import tasks")
    import_source = import_parser.add_mutually_exclusive_group(required=True)
    import_source.add_argument("--document", help="Path to PRD/FRD/TDD document")
    import_source.add_argument("--csv", help="Path to CSV file")
    import_source.add_argument("--json", help="Path to JSON file")
    
    import_parser.add_argument("--folder", help="Filter by folder name")
    import_parser.add_argument("--list", help="Filter by list name")
    import_parser.add_argument("--batch-size", type=int, default=50, help="Batch size for rate limiting")
    import_parser.add_argument("--dry-run", action="store_true", help="Preview without importing")
    import_parser.add_argument("--auto-verify", action="store_true", help="Auto-verify after import")
    
    # Verify command
    verify_parser = subparsers.add_parser("verify", help="Verify import")
    verify_parser.add_argument("--csv", help="Path to source CSV")
    verify_parser.add_argument("--json", help="Path to source JSON")
    verify_parser.add_argument("--document", help="Path to source document")
    
    # True-up command
    trueup_parser = subparsers.add_parser("trueup", help="Fix missing tasks")
    trueup_parser.add_argument("--csv", help="Path to source CSV")
    trueup_parser.add_argument("--json", help="Path to source JSON")
    trueup_parser.add_argument("--document", help="Path to source document")
    trueup_parser.add_argument("--task", help="Only fix this specific task")
    
    # Pipeline command
    pipeline_parser = subparsers.add_parser("pipeline", help="Run complete automation pipeline")
    pipeline_source = pipeline_parser.add_mutually_exclusive_group(required=True)
    pipeline_source.add_argument("--document", help="Path to document")
    pipeline_source.add_argument("--csv", help="Path to CSV")
    pipeline_source.add_argument("--json", help="Path to JSON")
    pipeline_parser.add_argument("--batch-size", type=int, default=50, help="Batch size")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export ClickUp to CSV")
    export_parser.add_argument("--output", default="reports/export.csv", help="Output path")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Set debug mode
    if args.debug:
        setup_logger('clickup_automation', level="DEBUG")
    
    # Load configuration
    try:
        config = ConfigManager.load_config(args.config)
    except FileNotFoundError:
        logger.error(f" Config file not found: {args.config}")
        logger.info(" Run 'python scripts/configure.py' to create configuration")
        return 1
    except Exception as e:
        logger.error(f" Error loading config: {e}")
        return 1
    
    # Route to command handler
    commands = {
        "test": command_test,
        "import": command_import,
        "verify": command_verify,
        "trueup": command_trueup,
        "pipeline": command_pipeline,
        "export": command_export,
    }
    
    handler = commands.get(args.command)
    if handler:
        try:
            return handler(args, config)
        except KeyboardInterrupt:
            logger.warning("\n Operation cancelled by user")
            return 130
        except Exception as e:
            logger.error(f" Unexpected error: {e}", exc_info=args.debug)
            return 1
    else:
        logger.error(f" Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
