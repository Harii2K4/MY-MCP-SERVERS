# 🕷️ Crawl4AI MCP Server

A powerful **Model Context Protocol (MCP) server** for advanced web crawling and content extraction using Crawl4AI. Extract, clean, and format web content into LLM-friendly markdown with comprehensive metadata, tables, and intelligent filtering.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Claude Desktop Integration](#claude-desktop-integration)
- [MCP Tools](#mcp-tools)
- [MCP Prompts](#mcp-prompts)
- [Architecture](#architecture)
- [Usage Examples](#usage-examples)
- [Data Cleaning Pipeline](#data-cleaning-pipeline)
- [Development](#development)
- [Testing](#testing)
- [Contributing](#contributing)

---

## 🎯 Overview

Crawl4AI MCP Server provides a robust MCP interface to the powerful Crawl4AI web crawling library. It enables AI assistants like Claude to:

- **Extract web content** from single or multiple URLs concurrently
- **Clean and format** content into LLM-optimized markdown
- **Extract structured data** including tables, links, and metadata
- **Filter content** using BM25 relevance scoring
- **Process batches** with automatic parallel processing for large URL lists
- **Generate summaries** and research reports from crawled content

**Built with:**

- [Crawl4AI](https://github.com/unclecode/crawl4ai) - Advanced web crawling
- [FastMCP](https://github.com/jlowin/fastmcp) - MCP server framework
- Python 3.11+ with async/await support

---

## ✨ Features

### 🔧 Core Capabilities

- **🌐 Single Page Crawling**: Extract content from individual URLs with optional BM25 filtering
- **📦 Batch Crawling**: Process multiple URLs concurrently with automatic parallel processing (4 workers for >6 URLs)
- **🧹 Content Cleaning**: Automatic markdown formatting, table enhancement, and noise removal
- **📊 Table Extraction**: Extract and enhance tables with LLM-friendly metadata
- **🔗 Link Categorization**: Separate internal and external links
- **⚡ BM25 Filtering**: Filter content by relevance to search queries
- **📝 Structured Prompts**: Pre-built prompts for summaries and research reports
- **🪵 Comprehensive Logging**: Centralized logging with automatic rotation

### 🛠️ Technical Features

- **Headless Browser**: JavaScript rendering support
- **Cache Mode**: Enabled for performance optimization
- **Robots.txt Compliance**: Respects crawling rules
- **Iframe Processing**: Extracts content from embedded frames
- **Overlay Removal**: Removes popups and overlay elements
- **UTF-8 Support**: Full Unicode character support (Windows compatible)

---

## 📦 Installation

### Prerequisites

- Python 3.11 or higher
- pip package manager
- Playwright browsers (installed automatically)

### Step 1: Clone or Download

```bash
cd path/to/Crawl4AI-MCP
```

### Step 2: Install Dependencies

**Note**: This project doesn't have a `requirements.txt` file. Install dependencies manually:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Install core dependencies
pip install crawl4ai fastmcp pydantic

# Install Playwright browsers (required for crawling)
playwright install
```

### Step 3: Verify Installation

```bash
# Test the server
python server.py
```

You should see MCP server initialization messages in the console.

---

## 🔌 Claude Desktop Integration

To use this MCP server with Claude Desktop, you need to configure the `claude_desktop_config.json` file.

### Step 1: Locate Configuration File

**Windows:**

```
%APPDATA%\Claude\claude_desktop_config.json
```

**macOS:**

```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Linux:**

```
~/.config/Claude/claude_desktop_config.json
```

### Step 2: Add Server Configuration

Edit `claude_desktop_config.json` and add the Crawl4AI MCP server:

```json
{
  "mcpServers": {
    "crawl4ai": {
      "command": "python",
      "args": ["c:\\path\\to\\Crawl4AI-MCP\\server.py"],
      "env": {
        "PYTHONPATH": "c:\\path\\to\\Crawl4AI-MCP",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

**Important Notes:**

- Replace `c:\\path\\to\\Crawl4AI-MCP` with the **absolute path** to your installation
- Use double backslashes (`\\`) on Windows
- Use forward slashes (`/`) on macOS/Linux
- Ensure the Python environment has all dependencies installed
- If using a virtual environment, use the full path to the venv's Python executable

**Example with Virtual Environment (Windows):**

```json
{
  "mcpServers": {
    "crawl4ai": {
      "command": "c:\\path\\to\\Crawl4AI-MCP\\venv\\Scripts\\python.exe",
      "args": ["c:\\path\\to\\Crawl4AI-MCP\\server.py"],
      "env": {
        "PYTHONPATH": "c:\\path\\to\\Crawl4AI-MCP",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop

After saving the configuration:

1. **Completely quit** Claude Desktop (not just close the window)
2. **Restart** Claude Desktop
3. The MCP server should now be available

### Step 4: Verify Connection

In Claude Desktop, try:

```
Can you crawl https://example.com?
```

If configured correctly, Claude will use the `crawl_webpage` tool to fetch and extract the content.

---

## 🔨 MCP Tools

The server provides **2 core MCP tools** for web crawling:

### 1. `crawl_webpage` - Single URL Crawling

**Purpose**: Extract and clean content from a single webpage with optional BM25 filtering.

**Parameters:**

- `url` (str, required): Target webpage URL
- `args` (dict, optional): Configuration options
  - `BM25_filter` (bool): Enable BM25 content filtering (default: `False`)
  - `query` (str): Search query for BM25 filtering (required if `BM25_filter=True`)
  - `bm25_threshold` (str): Minimum relevance score (default: `"1.2"`)

**Returns:**

```python
{
  "success": bool,
  "content": str,  # Cleaned markdown content
  "metadata": {
    "stats": {...},  # Content statistics
    "tables": [...],  # Extracted tables
    "url": str,
    "sections_count": int
  },
  "http_status_code": int,
  "links": {
    "internal": [...],
    "external": [...]
  },
  "error": str  # Error message if failed
}
```

**Example Use Cases:**

- Extract documentation pages
- Filter content by topic using BM25
- Extract tables from data pages
- Build knowledge bases from web sources

---

### 2. `crawl_multiple_webpages` - Batch URL Crawling

**Purpose**: Crawl multiple URLs concurrently with automatic parallel processing.

**Parameters:**

- `urls` (list[str], required): List of URLs to crawl

**Returns:**

```python
{
  "responses": [SingleWebpageCrawlResponse, ...],
  "number_of_successes": int,
  "number_of_failures": int,
  "total_number_of_crawls": int,
  "error": str
}
```

**Performance:**

- **1-6 URLs**: Serial processing
- **7+ URLs**: Parallel processing with 4 workers
- **Automatic fallback**: Falls back to serial if parallel fails

**Example Use Cases:**

- Batch documentation crawling
- Multi-source research data collection
- Sitemap extraction
- Content monitoring across multiple pages

---

## 📝 MCP Prompts

The server includes **3 pre-built prompt templates** for common tasks:

### 1. `summary_tldr_prompt` - Quick Summaries

**Purpose**: Create concise TLDR summaries of crawled content.

**Parameters:**

- `urls` (list[str]): URLs to summarize

**Output**: Structured summary with:

- TLDR (1-2 sentences)
- Quick summary (3-5 sentences)
- Key points
- Actionable takeaways
- Cross-URL comparison (for multiple URLs)

---

### 2. `single_url_response_prompt` - Single URL Research

**Purpose**: Generate comprehensive research reports for a single URL.

**Parameters:**

- `url` (str): URL to analyze
- `task` (str): Research task description

**Output**: Detailed research report formatted for the specified task.

---

### 3. `multiple_source_research_prompt` - Multi-Source Research

**Purpose**: Create research reports from multiple sources.

**Parameters:**

- `urls` (list[str]): URLs to analyze
- `task` (str): Research task description

**Output**: Comprehensive report synthesizing information from all sources.

---

## 🏗️ Architecture

### Project Structure

```
Crawl4AI-MCP/
├── server.py                      # Main MCP server entry point
├── models.py                      # Pydantic response models
├── logging_config.py              # Centralized logging configuration
├── logs/                          # Auto-generated log files
│   └── crawl4ai_mcp.log          # Current log file
├── mcp_components/
│   ├── tools/
│   │   ├── simple_crawl.py       # Single URL crawling tool
│   │   ├── multiple_crawl.py     # Batch URL crawling tool
│   │   └── deep_crawl.py         # Deep crawling (future)
│   └── prompts/
│       ├── url_summary_tldr_prompt.xml
│       ├── simple_crawl_research_prompt.xml
│       └── multi_source_research_prompt.xml
├── data_cleaning/                 # Content cleaning pipeline
│   ├── pipeline.py               # Main orchestration
│   ├── cleaner.py                # Core cleaning functions
│   ├── formatters.py             # Formatting utilities
│   ├── section_splitter.py       # Section management
│   └── README.md                 # Data cleaning documentation
├── utils/
│   └── process_single_crawled_url.py  # Result processing utility
├── tests/
│   └── test_logging.py           # Logging unit tests
└── README.md                      # This file
```

### Data Flow

```
1. Claude Desktop → MCP Protocol → server.py
2. server.py → Tool Function (simple_crawl / multiple_crawl)
3. Tool → Crawl4AI AsyncWebCrawler
4. Crawl4AI → Web Content Extraction
5. Raw Content → Data Cleaning Pipeline
6. Cleaned Content → process_single_result()
7. Structured Response → Claude Desktop
```

### Key Components

**FastMCP Server (`server.py`)**

- Handles MCP protocol communication
- Registers tools and prompts
- Manages server lifecycle
- UTF-8 encoding for Windows compatibility

**Crawl Tools**

- `simple_crawl.py`: Single URL crawling with BM25 filtering
- `multiple_crawl.py`: Batch crawling with parallel processing

**Data Cleaning Pipeline**

- Removes navigation and noise
- Formats code blocks
- Enhances tables with metadata
- Splits content into sections
- Generates TOC and statistics

**Logging System**

- Centralized configuration
- Dual output (console + file)
- Automatic rotation (10MB, 5 backups)
- Standardized format across all modules

---

## 💡 Usage Examples

### Example 1: Basic Single URL Crawl

**In Claude Desktop:**

```
Can you crawl https://docs.python.org/3/library/asyncio.html?
```

**Programmatic Usage:**

```python
from mcp_components.tools.simple_crawl import simple_crawl_tool_function
import asyncio

async def main():
    result = await simple_crawl_tool_function(
        url="https://docs.python.org/3/library/asyncio.html",
        args={}
    )

    if result.success:
        print(f"✅ Crawled successfully!")
        print(f"📄 Content length: {len(result.content)} chars")
        print(f"📊 Tables found: {len(result.metadata['tables'])}")
        print(f"🔗 Links: {len(result.links['internal'])} internal, "
              f"{len(result.links['external'])} external")
    else:
        print(f"❌ Error: {result.error}")

asyncio.run(main())
```

---

### Example 2: BM25 Filtered Crawl

**In Claude Desktop:**

```
Can you crawl https://docs.python.org/3/library/asyncio.html
and extract only content related to "event loop"?
```

**Programmatic Usage:**

```python
result = await simple_crawl_tool_function(
    url="https://docs.python.org/3/library/asyncio.html",
    args={
        "BM25_filter": True,
        "query": "event loop",
        "bm25_threshold": "1.5"  # Stricter filtering
    }
)
```

---

### Example 3: Batch Crawling

**In Claude Desktop:**

```
Can you crawl these URLs and summarize them?
- https://example.com/page1
- https://example.com/page2
- https://example.com/page3
```

**Programmatic Usage:**

```python
from mcp_components.tools.multiple_crawl import multiple_crawl_tool_function

urls = [
    "https://example.com/page1",
    "https://example.com/page2",
    "https://example.com/page3"
]

result = await multiple_crawl_tool_function(urls)

print(f"✅ Success: {result.number_of_successes}/{result.total_number_of_crawls}")

for i, response in enumerate(result.responses, 1):
    if response.success:
        print(f"{i}. ✅ {response.metadata['url']}")
    else:
        print(f"{i}. ❌ {response.metadata['url']} - {response.error}")
```

---

### Example 4: Using Prompts for Summaries

**In Claude Desktop:**

```
Use the summary_tldr_prompt to summarize these URLs:
- https://example.com/article1
- https://example.com/article2
```

Claude will automatically:

1. Crawl both URLs using `crawl_multiple_webpages`
2. Apply the `summary_tldr_prompt` template
3. Generate structured TLDR summaries for each URL

---

## 🧹 Data Cleaning Pipeline

The server includes a sophisticated data cleaning module that processes raw crawled content into LLM-optimized markdown. For detailed documentation, see [`data_cleaning/README.md`](data_cleaning/README.md).

### Key Features

- **Navigation Removal**: Strips nav, sidebar, and header elements
- **Code Block Cleaning**: Removes line numbers while preserving structure
- **Table Enhancement**: Adds metadata comments for LLM understanding
- **Section Management**: Hierarchical content organization
- **TOC Generation**: Automatic table of contents
- **Statistics**: Detailed content analysis

### Quick Example

```python
from data_cleaning import clean_and_format_content

result = clean_and_format_content(
    content=raw_markdown,
    tables=extracted_tables,
    include_toc=True,
    include_metadata=True
)

print(result['cleaned_content'])
print(result['stats'])
```

---

## 🔧 Development

### Running the Server

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Run server
python server.py
```

### Viewing Logs

Log files are in the `logs/` directory:

- **Current log**: `logs/crawl4ai_mcp.log`
- **Rotated logs**: `logs/crawl4ai_mcp.log.1`, `.2`, etc.

### Using the Logging System

```python
from logging_config import get_logger

logger = get_logger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message", exc_info=True)
```

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Tests

```bash
# Logging tests only
pytest tests/test_logging.py -v
```

### Manual Testing

```python
# Test simple crawl
python test.py

# Test with pickling
python test_pickle_simple.py
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

### Code Style

1. **Follow PEP8** coding standards
2. **Add docstrings** to all functions (Google style)
3. **Use type hints** for function parameters and returns
4. **Use the centralized logging system** (`logging_config.get_logger()`)

### Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new features
5. Update documentation
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Testing Requirements

- All new features must include unit tests
- Existing tests must pass
- Code coverage should not decrease

## 🆘 Support

For issues, questions, or contributions:

- **GitHub Issues**: [Report bugs or request features]
- **Discussions**: [Ask questions or share ideas]
- **Documentation**: See individual module READMEs for detailed guides

---

## 🙏 Acknowledgments

- [Crawl4AI](https://github.com/unclecode/crawl4ai) - Powerful web crawling library
- [FastMCP](https://github.com/jlowin/fastmcp) - MCP server framework
- [Playwright](https://playwright.dev/) - Browser automation

---
