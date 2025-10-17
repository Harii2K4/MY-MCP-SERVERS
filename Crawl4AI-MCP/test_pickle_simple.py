#!/usr/bin/env python3
"""
Test script to check if data cleaning functions are pickle-able for ProcessPoolExecutor
"""

import pickle
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_pickle_function(func, name):
    """Test if a function can be pickled"""
    try:
        pickle.dumps(func)
        print(f"[OK] {name} - Pickle-able")
        return True
    except Exception as e:
        print(f"[FAIL] {name} - NOT pickle-able: {e}")
        return False

def main():
    print("Testing data cleaning functions for ProcessPoolExecutor compatibility...")
    print("=" * 60)
    
    # Test main pipeline function
    try:
        from data_cleaning.pipeline import clean_and_format_content
        test_pickle_function(clean_and_format_content, "clean_and_format_content")
    except Exception as e:
        print(f"[FAIL] Failed to import clean_and_format_content: {e}")
    
    # Test individual cleaning functions
    try:
        from data_cleaning.cleaner import clean_all, remove_navigation, clean_code_blocks
        test_pickle_function(clean_all, "clean_all")
        test_pickle_function(remove_navigation, "remove_navigation")
        test_pickle_function(clean_code_blocks, "clean_code_blocks")
    except Exception as e:
        print(f"[FAIL] Failed to import cleaner functions: {e}")
    
    # Test formatting functions
    try:
        from data_cleaning.formatters import format_for_llm, create_table_of_contents, chunk_content
        test_pickle_function(format_for_llm, "format_for_llm")
        test_pickle_function(create_table_of_contents, "create_table_of_contents")
        test_pickle_function(chunk_content, "chunk_content")
    except Exception as e:
        print(f"[FAIL] Failed to import formatters: {e}")
    
    # Test section_splitter classes
    try:
        from data_cleaning.section_splitter import Section
        test_pickle_function(Section, "Section class")
    except Exception as e:
        print(f"[FAIL] Failed to import Section class: {e}")
    
    print("\n" + "=" * 60)
    print("Testing complete!")

if __name__ == "__main__":
    main()