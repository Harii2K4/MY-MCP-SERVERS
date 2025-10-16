"""
file: test.py
description: Test file for testing and experimeenting with Crawl4Ai capabilities
"""

import asyncio
import json
from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig,CacheMode,DefaultMarkdownGenerator
from data_cleaning import clean_and_format_content

import sys
from pathlib import Path


# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


async def main():
    browser_config=BrowserConfig(headless=True,verbose=True)
    md_generator = DefaultMarkdownGenerator(
        options={
            "ignore_links": True, 
            "escape_html": False,
        }
    )
    run_config=CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        exclude_external_links=True,
        process_iframes=True,
        remove_overlay_elements=True,
        markdown_generator=md_generator
        
    )
    async with AsyncWebCrawler(config=browser_config) as crawler:
        print("Scrapping started")
        result = await crawler.arun("https://afd.calpoly.edu/web/sample-tables",config=run_config)
        file_content="" ""

        if result.success:
            file_content+="\n\nRaw markdown from cleaned html\n\n"+result.markdown.raw_markdown # Raw markdown from cleaned html
        else:
            file_content+="\n\nFailed to crawl page\n\n"+result.error # Error message
        file_content+="\n\nInternal links\n\n"
        for index,link in enumerate(result.links["internal"]):
            file_content+=str(index+1)+". "+link["href"]+"\n"
        # Extract tables from crawl result
        tables = result.tables
        print(f"\n📊 Found {len(tables)} tables on the page\n")
        
        # Clean and format content with table integration
        cleaned_result = clean_and_format_content(
            file_content,                    # Required: Your raw markdown content (string)
            
            # Table Formatting (NEW)
            tables=tables,                # List[Dict]: Table dictionaries from Crawl4AI

            
            # Content Enhancement
            include_toc=True,          # bool: Add table of contents
            include_metadata=True,     # bool: Add document metadata header
            
            # Output Options
            chunk_size=None,            # int: Split into chunks (e.g., 4000 for 4K chars)
            output_format='single'      # str: 'single', 'sections', or 'chunks'
        )
        
        await crawler.close()
        
        # Save cleaned markdown content
        print(result.links)

if __name__ == "__main__":
    asyncio.run(main())
    print("\n💡 Tip: Check 'tables_metadata.json' for structured table data that LLMs can easily parse!")
