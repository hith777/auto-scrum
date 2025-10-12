# Project Structure Documentation

## Overview

This project follows a modular architecture with clear separation of concerns. Each module has a specific responsibility and minimal dependencies on other modules.

---

## Module Organization

### src/clickup/
**Purpose**: All ClickUp API interactions and task management

- `client.py` - Base API client with rate limiting
  - HTTP requests to ClickUp API
  - Authentication handling
  - Error handling and retries

- `folder_manager.py` - Folder and list management
  - Create/get folders
  - Create/get lists
  - Caching for performance

- `task_manager.py` - Task CRUD operations
  - Create tasks and subtasks
  - Update/delete tasks
  - Bulk import with batching
  - Preview functionality

- `verifier.py` - Import verification
  - Compare expected vs actual tasks
  - Generate verification reports
  - CSV diff functionality

- `reconciler.py` - Missing task reconciliation
  - Fix missing tasks from verification
  - Delete unexpected tasks
  - Reconcile from source files

### src/llm/
**Purpose**: LLM integration for intelligent document processing

- `client.py` - Unified LLM client
  - Support for OpenAI, Anthropic, and Google Gemini
  - Unified interface for multiple providers
  - Automatic fallback handling

- `document_processor.py` - Document analysis
  - Extract tasks from documents using LLM
  - Enrich task descriptions
  - Break down complex tasks
  - Analyze dependencies
  - Assess priorities

- `prompts.py` - Prompt templates
  - System prompts for different tasks
  - User prompt templates
  - Formatting utilities

### src/parsers/
**Purpose**: File format parsers

- `csv_parser.py` - CSV file handling
  - Parse CSV to task dictionaries
  - Validate CSV structure
  - Export tasks to CSV

- `json_parser.py` - JSON file handling
  - Parse JSON (flat or hierarchical)
  - Validate JSON structure
  - Export tasks to JSON

- `markdown_parser.py` - Markdown/text parsing
  - Header-based parsing
  - Checkbox/TODO detection
  - Priority and tag extraction
  - Fallback when LLM unavailable

### src/utils/
**Purpose**: Shared utilities

- `config.py` - Configuration management
  - Load from YAML and env vars
  - Deep merge configurations
  - Default configuration
  - Nested key access

- `logger.py` - Logging setup
  - Console and file logging
  - Configurable log levels
  - Timestamp formatting

- `rate_limiter.py` - API rate limiting
  - Token bucket algorithm
  - Time-based windows
  - Exponential backoff
  - Statistics tracking

---

## Data Flow

### Import Pipeline

```
Document/CSV/JSON
       ↓
   Parser (basic or LLM-enhanced)
       ↓
   Task Dictionaries
       ↓
   FolderManager (ensure folders/lists)
       ↓
   TaskManager (create tasks)
       ↓
   ClickUp API
```

### Verification Pipeline

```
Source File
       ↓
   Parser
       ↓
   Expected Tasks
       ↓
   ClickUp API (fetch actual)
       ↓
   TaskVerifier (compare)
       ↓
   Verification Report
       ↓
   TaskReconciler (fix mismatches)
```

### LLM Processing Pipeline

```
Document File
       ↓
   Read Content
       ↓
   LLMClient (analyze)
       ↓
   Structured Data
       ↓
   DocumentProcessor (convert)
       ↓
   Task Dictionaries
       ↓
   TaskManager (import)
```

---

## Configuration Hierarchy

1. **Default Configuration** (in ConfigManager.DEFAULT_CONFIG)
2. **config.yaml** (overrides defaults)
3. **Environment Variables** (overrides config.yaml)
4. **Command Line Args** (overrides all)

---

## Error Handling Strategy

### Graceful Degradation

1. **LLM Unavailable**: Falls back to basic parser
2. **API Errors**: Retry with exponential backoff
3. **Rate Limits**: Automatic waiting and retry
4. **Missing Dependencies**: Clear error messages

### Logging

- **DEBUG**: Detailed operation logs (file only)
- **INFO**: Progress and success messages
- **WARNING**: Non-fatal issues
- **ERROR**: Failures that stop operations

---

## Testing Strategy

### Unit Tests
- Test each module independently
- Mock external dependencies (API, LLM)
- Test edge cases and error handling

### Integration Tests
- Test module interactions
- Use test ClickUp workspace
- Verify end-to-end workflows

### Manual Testing
- Real document processing
- Different LLM providers
- Various document formats

---

## Extension Points

### Adding New LLM Providers

1. Add provider initialization in `LLMClient._init_<provider>()`
2. Add completion method in `LLMClient._complete_<provider>()`
3. Update configuration options

### Adding New File Formats

1. Create parser class in `src/parsers/`
2. Implement `parse()` method returning task dictionaries
3. Add to `main.py` import logic

### Custom Task Processing

1. Extend `DocumentProcessor` with new methods
2. Add prompts to `PromptTemplates`
3. Update task import pipeline

---

## Best Practices

### Module Design
- Single responsibility principle
- Minimal coupling between modules
- Dependency injection for testability
- Clear interfaces and contracts

### Error Messages
- User-friendly descriptions
- Actionable suggestions
- Include context (file names, task names)
- Use emoji for visual clarity

### Configuration
- Sensible defaults
- Easy override mechanism
- Validation at load time
- Clear documentation

### Performance
- Caching where appropriate
- Batch operations
- Rate limiting compliance
- Async where beneficial (future enhancement)

---

## Security Considerations

### API Keys
- Never commit to git
- Use .env files (in .gitignore)
- Validate before use
- Clear error messages without exposing keys

### Input Validation
- Sanitize file paths
- Validate JSON/CSV structure
- Check task name lengths
- Escape special characters

---

## Maintenance

### Regular Tasks
- Update dependencies
- Monitor API changes
- Review error logs
- Update documentation

### Version Updates
- Semantic versioning
- Changelog maintenance
- Migration guides
- Backward compatibility

---

## Future Enhancements

### Potential Features
- Async API calls for better performance
- Webhook support for real-time sync
- Custom field mapping
- Time tracking integration
- Attachment handling
- Comment synchronization
- Custom workflow automation
- Multi-workspace support
- Team member assignment
- Sprint/milestone planning

### Technical Improvements
- More comprehensive tests
- Performance profiling
- Caching layer (Redis)
- Queue system for large imports
- Real-time progress updates
- API response caching
- Parallel task creation
- Database backend for audit trail
