# Crawl4AI MCP Server

A Model Context Protocol (MCP) server for web crawling using Crawl4AI.

## Features

- **Simple Crawling**: Crawl single web pages and extract content
- **Centralized Logging**: Global logging configuration for consistent logging across all modules
- **Async Support**: Built with async/await for efficient crawling

## Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

### Using the Crawler

```python
from mcp_components.tools.simple_crawl import simple_crawl
import asyncio

async def main():
    result = await simple_crawl(
        url="https://example.com",
        use_BM25_filter=False,
        user_query=None
    )
    print(result)

asyncio.run(main())
```

### Using the Logging System

```python
from logging_config import get_logger

logger = get_logger(__name__)

logger.info("Application started")
logger.error("An error occurred", exc_info=True)
```

For detailed logging documentation, see [LOGGING_GUIDE.md](LOGGING_GUIDE.md).

## Project Structure

```
Crawl4AI-MCP/
├── logging_config.py          # Global logging configuration
├── logging_example.py         # Logging usage examples
├── LOGGING_GUIDE.md          # Comprehensive logging documentation
├── logs/                     # Auto-generated log files
├── mcp-components/
│   └── tools/
│       └── simple_crawl.py   # Web crawling tool
└── tests/
    └── test_logging.py       # Logging unit tests
```

## Logging

This project uses a centralized logging system with:

- **Dual output**: Console and file logging
- **Automatic rotation**: 10MB max file size, 5 backups
- **Standardized format**: Timestamp, module, level, function, line number, message
- **Easy integration**: Simple import and use in any module

See [LOGGING_GUIDE.md](LOGGING_GUIDE.md) for detailed documentation.

### Quick Logging Example

```python
from logging_config import get_logger

logger = get_logger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

## Testing

Run all tests:

```bash
pytest tests/ -v
```

Run logging tests only:

```bash
pytest tests/test_logging.py -v
```

## Development

### Running the Example

```bash
python logging_example.py
```

This will demonstrate the logging system and create sample log entries.

### Viewing Logs

Log files are stored in the `logs/` directory:
- Current log: `logs/crawl4ai_mcp.log`
- Rotated logs: `logs/crawl4ai_mcp.log.1`, `logs/crawl4ai_mcp.log.2`, etc.

## Contributing

1. Follow the existing code style
2. Add docstrings to all functions (Google style)
3. Use the centralized logging system
4. Write unit tests for new features
5. Update documentation as needed

## License

[Add your license here]

## Support

[Add support information here]
