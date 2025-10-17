"""
file: cleaner.py
description: Core cleaning functions for removing unwanted content and formatting from the raw content scraped from websites.
             Implements the removal of navbar and sidebar content from the beginning of the document.
             Implenets cleaning of text and striping space from the content.
             
"""

import re
from typing import List
import sys
import os 
#add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def remove_navigation(content: str) -> str:
    """
    Remove navigation and sidebar content from the beginning of the document.
    
    Starts content from the first markdown header (#).
    
    Args:
        content (str): Raw content with navigation/sidebar elements.
        
    Returns:
        str: Content starting from first markdown header.
    """
    lines = content.split('\n')
    
    # Find the first line that starts with a single '#' (markdown header)
    for i, line in enumerate(lines):
        if line.strip().startswith('#') and line.strip().split(' ')[1]!="#":
            # Return content from this line onward
            return '\n'.join(lines[i:])
    
    # If no header found, return original content
    return content


def clean_code_blocks(content: str) -> str:
    """
    Remove line numbers from code blocks while preserving code structure.
    
    Handles multiple patterns:
    - Standalone numbers at start of lines (1, 2, 3...)
    - Numbers with arrows (1→, 2→, 3→...)
    - Numbers in various formats within code blocks
    
    Args:
        content (str): Content with code blocks containing line numbers.
        
    Returns:
        str: Content with cleaned code blocks.
    """
    lines = content.split('\n')
    cleaned_lines = []
    in_code_block = False
    code_fence_pattern = re.compile(r'^```')
    
    for line in lines:
        # Check if we're entering or exiting a code block
        if code_fence_pattern.match(line.strip()):
            in_code_block = not in_code_block
            cleaned_lines.append(line)
            continue
        
        if in_code_block:
            # Remove line numbers from code blocks
            # Pattern 1: Numbers with arrows (1→, 2→, etc.)
            cleaned_line = re.sub(r'^\s*\d+→\s*', '', line)
            
            # Pattern 2: Just numbers at the start (1, 2, 3, etc.)
            if cleaned_line == line:  # If pattern 1 didn't match
                cleaned_line = re.sub(r'^\s*\d+\s*$', '', line)
                if cleaned_line == '':  # Empty line after removing number
                    continue  # Skip empty lines that were just line numbers
                
                # Pattern 3: Number followed by content
                cleaned_line = re.sub(r'^\s*\d+\s+', '', line)
            
            cleaned_lines.append(cleaned_line)
        else:
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


def remove_empty_lines(content: str, max_consecutive: int = 2) -> str:
    """
    Remove excessive empty lines while preserving document structure.
    
    Args:
        content (str): Content with potential excessive empty lines.
        max_consecutive (int): Maximum number of consecutive empty lines to keep.
        
    Returns:
        str: Content with cleaned empty lines.
    """
    lines = content.split('\n')
    cleaned_lines = []
    empty_count = 0
    
    for line in lines:
        if line.strip() == '':
            empty_count += 1
            if empty_count <= max_consecutive:
                cleaned_lines.append(line)
        else:
            empty_count = 0
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


def clean_special_characters(content: str) -> str:
    """
    Clean special characters that may interfere with LLM processing.
    
    Args:
        content (str): Content with potential problematic characters.
        
    Returns:
        str: Cleaned content.
    """
    # Remove zero-width spaces and other invisible characters
    content = re.sub(r'[\u200B-\u200D\uFEFF]', '', content)
    
    # Normalize quotes
    content = content.replace('"', '"').replace('"', '"')
    content = content.replace(''', "'").replace(''', "'")
    
    return content


def clean_all(content: str) -> str:
    """
    Apply all cleaning operations in the correct order.
    
    Args:
        content (str): Raw content to clean.
        
    Returns:
        str: Fully cleaned content.
    """
    # Step 1: Remove navigation/sidebar
    content = remove_navigation(content)
    
    # Step 2: Clean code blocks
    content = clean_code_blocks(content)
    
    # Step 3: Clean special characters
    content = clean_special_characters(content)
    
    # Step 4: Remove excessive empty lines
    content = remove_empty_lines(content)
    
    return content
