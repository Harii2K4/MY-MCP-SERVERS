"""
Data cleaning and formatting module for crawled documentation.

This module provides utilities to clean and format crawled web content,
specifically designed for preparing documentation for LLM consumption.
"""

from .pipeline import clean_and_format_content
from .cleaner import remove_navigation, clean_code_blocks
from .section_splitter import split_into_sections
from .formatters import format_for_llm


__all__ = [
    'clean_and_format_content',
    'remove_navigation',
    'clean_code_blocks',
    'split_into_sections',
    'format_for_llm',
    'format_table_to_markdown',
    'format_tables_list',
    'extract_tables_from_crawl_output'
]

__version__ = '1.1.0'
