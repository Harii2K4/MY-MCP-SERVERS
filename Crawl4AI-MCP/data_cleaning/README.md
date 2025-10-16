# Data Cleaning and Formatting Module

This module provides comprehensive tools for cleaning and formatting crawled web documentation, optimizing it for LLM consumption.

## Features

### 🧹 Cleaning Operations

1. **Navigation Removal**: Automatically removes navigation, sidebar, and header elements
2. **Code Block Cleaning**: Removes line numbers from code blocks while preserving structure
3. **Character Normalization**: Cleans special characters and normalizes quotes
4. **Empty Line Management**: Removes excessive blank lines

### 📑 Section Management

1. **Hierarchical Splitting**: Organizes content by markdown headers
2. **Section Navigation**: Easy access to specific sections
3. **Statistics**: Detailed analysis of document structure

### 🎨 Formatting

1. **LLM Optimization**: Formats content for optimal LLM processing
2. **Table of Contents**: Automatic TOC generation
3. **Chunking**: Intelligent content splitting for context windows
4. **Metadata**: Optional document metadata inclusion

## Usage

### Basic Usage

```python
from data_cleaning import clean_and_format_content

# Read your crawled content
with open('output.txt', 'r') as f:
    raw_content = f.read()

# Clean and format
result = clean_and_format_content(
    raw_content,
    include_toc=True,
    include_metadata=True
)

# Get the cleaned content
cleaned = result['cleaned_content']

# View statistics
print(result['stats'])
```

### Process a File

```python
from data_cleaning.pipeline import process_file

result = process_file(
    input_path='output.txt',
    output_path='cleaned_output.md',
    include_toc=True,
    include_metadata=True
)

print(f"Processed! Reduced size by {result['stats']['reduction_percentage']}%")
```

### Create Chunks for LLM

```python
from data_cleaning import clean_and_format_content

result = clean_and_format_content(
    raw_content,
    chunk_size=4000,  # Characters per chunk
    output_format='chunks'
)

# Access chunks
for i, chunk in enumerate(result['chunks'], 1):
    print(f"Chunk {i}: {len(chunk)} characters")
```

### Work with Sections

```python
from data_cleaning import clean_and_format_content
from data_cleaning.section_splitter import get_section_by_title

result = clean_and_format_content(raw_content)

# Get all sections
sections = result['sections']

# Find specific section
api_section = get_section_by_title(sections, "API Reference")
if api_section:
    print(api_section.content)
```

### Batch Processing

```python
from data_cleaning.pipeline import batch_process_directory

results = batch_process_directory(
    input_dir='./crawled_docs',
    output_dir='./cleaned_docs',
    file_pattern='*.txt',
    include_toc=True
)

print(f"Processed {len(results)} files")
```

## Module Structure

```
data_cleaning/
├── __init__.py              # Package initialization
├── cleaner.py               # Core cleaning functions
├── section_splitter.py      # Section management
├── formatters.py            # Formatting utilities
├── pipeline.py              # Main orchestration
└── README.md               # This file
```

## API Reference

### `clean_and_format_content()`

Main pipeline function.

**Parameters:**
- `content` (str): Raw content to process
- `include_toc` (bool): Add table of contents
- `include_metadata` (bool): Add document metadata
- `chunk_size` (Optional[int]): Enable chunking
- `output_format` (str): 'single', 'sections', or 'chunks'

**Returns:**
- Dictionary with keys:
  - `cleaned_content`: Processed content
  - `sections`: List of Section objects
  - `stats`: Document statistics
  - `chunks`: Content chunks (if enabled)

### `process_file()`

Process a file through the pipeline.

**Parameters:**
- `input_path` (str): Path to input file
- `output_path` (Optional[str]): Where to save output
- `**kwargs`: Additional arguments for `clean_and_format_content()`

### Individual Functions

#### Cleaner Functions
- `remove_navigation(content)`: Remove nav/sidebar content
- `clean_code_blocks(content)`: Remove code line numbers
- `clean_special_characters(content)`: Normalize characters
- `remove_empty_lines(content)`: Clean excessive blanks

#### Section Functions
- `split_into_sections(content)`: Split by headers
- `get_section_by_title(sections, title)`: Find section
- `flatten_sections(sections)`: Flatten hierarchy

#### Formatter Functions
- `format_for_llm(content)`: Optimize for LLM
- `create_table_of_contents(sections)`: Generate TOC
- `chunk_content(content, max_chunk_size)`: Split content

## Examples

### Example 1: Quick Clean

```python
from data_cleaning import clean_and_format_content

with open('output.txt') as f:
    result = clean_and_format_content(f.read())

with open('cleaned.md', 'w') as f:
    f.write(result['cleaned_content'])
```

### Example 2: With Statistics

```python
from data_cleaning.pipeline import process_file, get_cleaning_summary

result = process_file('output.txt', 'cleaned.md')
print(get_cleaning_summary(result['stats']))
```

### Example 3: Section Analysis

```python
from data_cleaning import clean_and_format_content
from data_cleaning.section_splitter import flatten_sections

result = clean_and_format_content(content)

flat_sections = flatten_sections(result['sections'])
for section in flat_sections:
    print(f"{'#' * section.level} {section.title}")
    print(f"  Lines: {len(section.content.split(chr(10)))}")
```

## Best Practices

1. **Always check statistics** after cleaning to verify quality
2. **Use chunking** when feeding to LLMs with limited context
3. **Include TOC** for long documents to help LLM navigation
4. **Save original files** before processing
5. **Test on sample** before batch processing

## Regex Patterns Used

The module uses several regex patterns for cleaning:

- **Line numbers**: `^\s*\d+→\s*` (matches `1→`, `2→`, etc.)
- **Plain numbers**: `^\s*\d+\s*` (matches standalone line numbers)
- **Headers**: `^#{1,6}\s+` (matches markdown headers)
- **Code blocks**: `^```` (matches code fence markers)

## Performance

Typical processing times (approximate):
- Small file (< 100KB): < 1 second
- Medium file (100KB - 1MB): 1-3 seconds
- Large file (> 1MB): 3-10 seconds

## Contributing

When adding new cleaning functions:

1. Add the function to appropriate module
2. Include Google-style docstrings
3. Add unit tests
4. Update this README
5. Ensure type hints are included

## Version

Current version: 1.0.0
