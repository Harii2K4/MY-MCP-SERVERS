"""
file: section_splitter.py
description:Section splitting utilities for organizing markdown content.Implents splitting of section and flattening sections for output.Defines the section dataclass
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass

#add system path
import sys
import os 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@dataclass
class Section:
    """
    Represents a documentation section with hierarchical structure.
    
    Attributes:
        level (int): Header level (1-6).
        title (str): Section title.
        content (str): Section content including subsections.
        line_number (int): Starting line number in original document.
    """
    level: int
    title: str
    content: str
    line_number: int
    subsections: List['Section'] = None
    
    def __post_init__(self):
        """Initialize subsections list if not provided."""
        if self.subsections is None:
            self.subsections = []


def extract_header_info(line: str) -> Optional[tuple]:
    """
    Extract header level and title from a markdown header line.
    
    Args:
        line (str): Line to check for header.
        
    Returns:
        Optional[tuple]: (level, title) if header found, None otherwise.
    """
    match = re.match(r'^(#{1,6})\s+(.+)$', line.strip())
    if match:
        level = len(match.group(1))
        title = match.group(2).strip()
        return (level, title)
    return None


def split_into_sections(content: str, include_subsections: bool = True) -> List[Section]:
    """
    Split markdown content into hierarchical sections based on headers.
    
    Args:
        content (str): Markdown content to split.
        include_subsections (bool): Whether to create hierarchical structure.
        
    Returns:
        List[Section]: List of top-level sections with optional nested subsections.
    """
    lines = content.split('\n')
    sections = []
    current_section = None
    current_content = []
    
    for i, line in enumerate(lines):
        header_info = extract_header_info(line)
        
        if header_info:
            # Save previous section if exists
            if current_section:
                current_section.content = '\n'.join(current_content).strip()
                sections.append(current_section)
            
            # Create new section
            level, title = header_info
            current_section = Section(
                level=level,
                title=title,
                content='',
                line_number=i + 1
            )
            current_content = [line]  # Include the header in content
        else:
            if current_section:
                current_content.append(line)
            else:
                # Content before first header (shouldn't happen after cleaning)
                current_content.append(line)
    
    # Save last section
    if current_section:
        current_section.content = '\n'.join(current_content).strip()
        sections.append(current_section)
    
    if include_subsections:
        return _organize_hierarchically(sections)
    
    return sections


def _organize_hierarchically(sections: List[Section]) -> List[Section]:
    """
    Organize flat list of sections into hierarchical structure.
    
    Args:
        sections (List[Section]): Flat list of sections.
        
    Returns:
        List[Section]: Hierarchically organized sections.
    """
    if not sections:
        return []
    
    root_sections = []
    section_stack = []
    
    for section in sections:
        # Remove all sections from stack with level >= current level
        while section_stack and section_stack[-1].level >= section.level:
            section_stack.pop()
        
        if not section_stack:
            # This is a root-level section
            root_sections.append(section)
        else:
            # This is a subsection of the last item in stack
            section_stack[-1].subsections.append(section)
        
        section_stack.append(section)
    
    return root_sections


def get_section_by_title(sections: List[Section], title: str, 
                        case_sensitive: bool = False) -> Optional[Section]:
    """
    Find a section by its title.
    
    Args:
        sections (List[Section]): List of sections to search.
        title (str): Title to search for.
        case_sensitive (bool): Whether search should be case-sensitive.
        
    Returns:
        Optional[Section]: Found section or None.
    """
    search_title = title if case_sensitive else title.lower()
    
    for section in sections:
        section_title = section.title if case_sensitive else section.title.lower()
        if section_title == search_title:
            return section
        
        # Search in subsections recursively
        if section.subsections:
            result = get_section_by_title(section.subsections, title, case_sensitive)
            if result:
                return result
    
    return None


def flatten_sections(sections: List[Section]) -> List[Section]:
    """
    Flatten hierarchical sections into a flat list.
    
    Args:
        sections (List[Section]): Hierarchical sections.
        
    Returns:
        List[Section]: Flattened list of all sections.
    """
    flat_list = []
    
    for section in sections:
        flat_list.append(section)
        if section.subsections:
            flat_list.extend(flatten_sections(section.subsections))
    
    return flat_list


def get_section_count(sections: List[Section]) -> Dict[str, int]:
    """
    Get statistics about sections.
    
    Args:
        sections (List[Section]): Sections to analyze.
        
    Returns:
        Dict[str, int]: Statistics including total count and count per level.
    """
    flat_sections = flatten_sections(sections)
    
    stats = {
        'total': len(flat_sections),
        'by_level': {}
    }
    
    for section in flat_sections:
        level_key = f'level_{section.level}'
        stats['by_level'][level_key] = stats['by_level'].get(level_key, 0) + 1
    
    return stats
