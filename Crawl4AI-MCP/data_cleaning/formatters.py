"""
file: formatters.py
description: Formatting utilities for preparing content for LLM consumption.
             Implements header normalisation ,adding of Table of contents and chunking and section markers of content.
"""

import re
from typing import List, Optional
from data_cleaning.section_splitter import Section

#add system path 
import sys
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def format_for_llm(content: str, max_section_length: Optional[int] = None,
                   include_metadata: bool = False) -> str:
    """
    Format cleaned content optimally for LLM consumption.
    
    Args:
        content (str): Cleaned markdown content.
        max_section_length (Optional[int]): Maximum length for each section (for chunking).
        include_metadata (bool): Whether to include metadata comments.
        
    Returns:
        str: Formatted content ready for LLM.
    """
    formatted = content
    
    # Add document metadata if requested
    if include_metadata:
        metadata_header = _create_metadata_header(content)
        formatted = f"{metadata_header}\n\n{formatted}"
    
    # Ensure consistent spacing around headers
    formatted = _normalize_header_spacing(formatted)
    
    # Ensure code blocks are properly formatted
    formatted = _normalize_code_blocks(formatted)
    
    return formatted.strip()


def _create_metadata_header(content: str) -> str:
    """
    Create a metadata header with document statistics.
    
    Args:
        content (str): Content to analyze.
        
    Returns:
        str: Metadata header as markdown comment.
    """
    lines = content.split('\n')
    code_blocks = len(re.findall(r'^```', content, re.MULTILINE)) // 2
    headers = len(re.findall(r'^#{1,6}\s+', content, re.MULTILINE))
    
    metadata = f"""<!-- Document Metadata
Total Lines: {len(lines)}
Headers: {headers}
Code Blocks: {code_blocks}
Generated for LLM consumption
-->"""
    
    return metadata


def _normalize_header_spacing(content: str) -> str:
    """
    Ensure consistent spacing around markdown headers.
    
    Args:
        content (str): Content to normalize.
        
    Returns:
        str: Content with normalized header spacing.
    """
    lines = content.split('\n')
    normalized = []
    prev_was_header = False
    
    for i, line in enumerate(lines):
        is_header = bool(re.match(r'^#{1,6}\s+', line.strip()))
        
        if is_header:
            # Add blank line before header (except for first line)
            if i > 0 and normalized and normalized[-1].strip() != '':
                normalized.append('')
            normalized.append(line)
            prev_was_header = True
        else:
            # Add blank line after header if next line is not empty
            if prev_was_header and line.strip() != '':
                if normalized and normalized[-1].strip() != '':
                    normalized.append('')
            normalized.append(line)
            prev_was_header = False
    
    return '\n'.join(normalized)


def _normalize_code_blocks(content: str) -> str:
    """
    Ensure code blocks have consistent formatting.
    
    Args:
        content (str): Content to normalize.
        
    Returns:
        str: Content with normalized code blocks.
    """
    lines = content.split('\n')
    normalized = []
    in_code_block = False
    
    for i, line in enumerate(lines):
        if re.match(r'^```', line.strip()):
            # Ensure blank line before code block (except first line)
            if not in_code_block and i > 0:
                if normalized and normalized[-1].strip() != '':
                    normalized.append('')
            
            normalized.append(line)
            in_code_block = not in_code_block
            
            # Ensure blank line after code block
            if not in_code_block and i < len(lines) - 1:
                if lines[i + 1].strip() != '':
                    normalized.append('')
        else:
            normalized.append(line)
    
    return '\n'.join(normalized)


def format_section_for_llm(section: Section, include_subsections: bool = True,
                           indent_level: int = 0) -> str:
    """
    Format a single section for LLM consumption.
    
    Args:
        section (Section): Section to format.
        include_subsections (bool): Whether to include subsections.
        indent_level (int): Indentation level for nested content.
        
    Returns:
        str: Formatted section.
    """
    formatted_parts = [section.content]
    
    if include_subsections and section.subsections:
        for subsection in section.subsections:
            formatted_parts.append(
                format_section_for_llm(subsection, include_subsections, indent_level + 1)
            )
    
    return '\n\n'.join(formatted_parts)


def create_table_of_contents(sections: List[Section], max_depth: int = 3) -> str:
    """
    Create a table of contents from sections.
    
    Args:
        sections (List[Section]): Sections to include in TOC.
        max_depth (int): Maximum depth to include.
        
    Returns:
        str: Formatted table of contents.
    """
    toc_lines = ["# Table of Contents\n"]
    
    def _add_section_to_toc(section: Section, depth: int = 0):
        if depth >= max_depth:
            return
        
        indent = "  " * depth
        # Create anchor link from title
        anchor = section.title.lower().replace(' ', '-')
        anchor = re.sub(r'[^\w\-]', '', anchor)
        
        toc_lines.append(f"{indent}- [{section.title}](#{anchor})")
        
        if section.subsections:
            for subsection in section.subsections:
                _add_section_to_toc(subsection, depth + 1)
    
    for section in sections:
        _add_section_to_toc(section)
    
    return '\n'.join(toc_lines)


def chunk_content(content: str, max_chunk_size: int = 4000,
                  overlap: int = 200) -> List[str]:
    """
    Split content into chunks suitable for LLM context windows.
    
    Args:
        content (str): Content to chunk.
        max_chunk_size (int): Maximum characters per chunk.
        overlap (int): Number of characters to overlap between chunks.
        
    Returns:
        List[str]: List of content chunks.
    """
    if len(content) <= max_chunk_size:
        return [content]
    
    chunks = []
    start = 0
    
    while start < len(content):
        end = start + max_chunk_size
        
        # Try to break at a paragraph boundary
        if end < len(content):
            # Look for double newline (paragraph break)
            break_point = content.rfind('\n\n', start, end)
            if break_point > start:
                end = break_point
            else:
                # Look for single newline
                break_point = content.rfind('\n', start, end)
                if break_point > start:
                    end = break_point
        
        chunks.append(content[start:end].strip())
        start = end - overlap
    
    return chunks


def add_section_markers(content: str) -> str:
    """
    Add visual markers to sections for better LLM comprehension.
    
    Args:
        content (str): Content to mark.
        
    Returns:
        str: Content with section markers.
    """
    lines = content.split('\n')
    marked_lines = []
    
    for line in lines:
        if re.match(r'^#{1,6}\s+', line.strip()):
            # Add marker before header
            level = len(re.match(r'^(#{1,6})', line.strip()).group(1))
            marker = '=' * (60 // level)
            marked_lines.append(marker)
            marked_lines.append(line)
            marked_lines.append(marker)
        else:
            marked_lines.append(line)
    
    return '\n'.join(marked_lines)
