"""
file: pipeline.py
description: Main data cleaning and formatting pipeline.Also has convinience functions for summary and section-wise output
"""

import os
from typing import Optional, Dict, Any, List
from pathlib import Path

from data_cleaning.cleaner import clean_all
from data_cleaning.section_splitter import split_into_sections, get_section_count, flatten_sections
from data_cleaning.formatters import (
    format_for_llm,
    create_table_of_contents,
    chunk_content,
    format_section_for_llm
)


#add system path
import sys
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def clean_and_format_content(
    content: str,
    include_toc: bool = False,
    include_metadata: bool = False,
    chunk_size: Optional[int] = None,
    output_format: str = 'single',
    tables: Optional[List[Dict[str, Any]]] = None,

) -> Dict[str, Any]:
    """
    Complete pipeline for cleaning and formatting crawled content for LLM consumption.
    
    This is the main entry point that orchestrates all cleaning and formatting operations.
    
    Args:
        content (str): Raw crawled content to process.
        include_toc (bool): Whether to include table of contents.
        include_metadata (bool): Whether to include document metadata.
        chunk_size (Optional[int]): If set, split content into chunks of this size.
        output_format (str): Output format - 'single', 'sections', or 'chunks'.
        tables (Optional[List[Dict[str, Any]]]): List of table dictionaries from Crawl4AI.
        
    Returns:
        Dict[str, Any]: Dictionary containing:
            - cleaned_content: Fully processed content (with tables reference section appended)
            - sections: List of Section objects
            - stats: Statistics about the document (includes tables_count if tables provided)
            - chunks: List of content chunks (if chunk_size is set)
            - tables: List of table dictionaries from Crawl4AI (if tables provided)
    """
    # Step 1: Clean the content
    cleaned = clean_all(content)
    
    # Step 2: Split into sections
    sections = split_into_sections(cleaned)
    
    # Step 3: Get statistics
    stats = get_section_count(sections)
    stats['original_length'] = len(content)
    stats['cleaned_length'] = len(cleaned)
    stats['reduction_percentage'] = round(
        ((len(content) - len(cleaned)) / len(content) * 100), 2
    ) if len(content) > 0 else 0
    
    # Step 4: Store tables for metadata and optionally add reference section
    tables_data = None
    if tables:
        # Store tables for inclusion in metadata
        tables_data = tables
    # Step 5: Format for LLM
    formatted_content = format_for_llm(cleaned, include_metadata=include_metadata)
    
    # Step 6: Optionally add table of contents
    if include_toc and sections:
        toc = create_table_of_contents(sections)
        formatted_content = f"{toc}\n\n{formatted_content}"
    
    # Step 7: Prepare result
    result = {
        'cleaned_content': formatted_content,
        'sections': sections,
        'stats': stats,
    }
    
    # Add tables to result if provided
    if tables_data:
        result['tables'] = tables_data
        result['stats']['tables_count'] = len(tables_data)
        
    
    # Step 8: Optionally create chunks
    if chunk_size:
        chunks = chunk_content(formatted_content, max_chunk_size=chunk_size)
        result['chunks'] = chunks
        result['stats']['chunk_count'] = len(chunks)
    
    # Step 9: Format based on output_format
    if output_format == 'sections':
        result['formatted_output'] = _format_as_sections(sections)
    elif output_format == 'chunks' and chunk_size:
        result['formatted_output'] = result.get('chunks', [])
    else:
        result['formatted_output'] = formatted_content
    
    return result


def _format_as_sections(sections) -> Dict[str, str]:
    """
    Format sections as a dictionary of title: content pairs.
    
    Args:
        sections: List of Section objects.
        
    Returns:
        Dict[str, str]: Dictionary mapping section titles to formatted content.
    """
    flat_sections = flatten_sections(sections)
    return {
        f"{section.level * '#'} {section.title}": format_section_for_llm(section, include_subsections=False)
        for section in flat_sections
    }






def get_cleaning_summary(stats: Dict[str, Any]) -> str:
    """
    Generate a human-readable summary of cleaning operations.
    
    Args:
        stats (Dict[str, Any]): Statistics from clean_and_format_content.
        
    Returns:
        str: Formatted summary.
    """
    summary_lines = [
        "Cleaning Summary",
        "=" * 50,
        f"Original Length: {stats['original_length']:,} characters",
        f"Cleaned Length: {stats['cleaned_length']:,} characters",
        f"Reduction: {stats['reduction_percentage']}%",
        f"Total Sections: {stats['total']}",
        "",
        "Sections by Level:",
    ]
    
    for level, count in sorted(stats.get('by_level', {}).items()):
        summary_lines.append(f"  {level}: {count}")
    
    if 'chunk_count' in stats:
        summary_lines.append(f"\nChunks Created: {stats['chunk_count']}")
    
    return '\n'.join(summary_lines)
