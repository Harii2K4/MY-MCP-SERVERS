"""
Simple crawl tool for Crawl4AI MCP server.

This module provides a single-page web crawling tool that extracts, cleans,
and formats content from a given URL. It supports BM25 content filtering,
table extraction, and link categorization.

Key Features:
    - Single URL crawling with headless browser
    - Optional BM25 content filtering based on user queries
    - Automatic table extraction and formatting
    - Internal/external link categorization
    - Content cleaning and markdown formatting
    - Comprehensive logging and error handling

Example:
    result = await simple_crawl_tool(
        url="https://example.com",
        args={"BM25_filter": True, "query": "search term", "bm25_threshold": 1.2}
    )
"""


# Crawl4AI imports
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.content_filter_strategy import BM25ContentFilter
from crawl4ai.content_scraping_strategy import LXMLWebScrapingStrategy

# Models imports
from models import SingleWebpageCrawlResponse

# Standard library imports
import asyncio
from typing import Dict, Any

# Add the project root to sys.path for relative imports
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import global logging
from logging_config import get_logger

# Import data cleaning pipeline
from data_cleaning.pipeline import clean_and_format_content,get_cleaning_summary

# Initialize logger for this module
logger = get_logger(__name__)

async def simple_crawl_tool_function(url: str, args: Dict[str, Any]) -> SingleWebpageCrawlResponse:
    """Crawl a single URL and return cleaned, formatted content with metadata.
    
    This function performs a comprehensive web crawl of a single page, extracting
    content, tables, and links. It supports optional BM25 filtering for targeted
    content extraction based on user queries.
    
    Args:
        url (str): The target URL to crawl (must be a valid HTTP/HTTPS URL).
        args (Dict[str, Any]): Configuration arguments for the crawler:
            - BM25_filter (bool, optional): Enable BM25 content filtering.
            - query (str, optional): Search query for BM25 filtering (required if BM25_filter is True).
            - bm25_threshold (str, optional): BM25 relevance threshold (default: "1.2").
    
    Returns:
        SingleWebpageCrawlResponse: Response object containing:
            - success (bool): Whether the crawl operation succeeded.
            - content (str): Cleaned and formatted markdown content with tables.
            - metadata (dict): Crawl metadata including:
                - stats (dict): Content statistics (sections, words, tables formatted, etc.).
                - tables (list): Extracted table dictionaries with headers and rows.
                - url (str): The crawled URL.
                - sections_count (int): Total number of content sections.
            - http_status_code (int): HTTP response status code.
            - links (dict): Categorized links:
                - internal (list): List of internal page links.
                - external (list): List of external links.
            - error (str, optional): Error message if crawl failed.
    
    Raises:
        Exception: Catches and logs all exceptions, returning them in the error field.
    
    Example:
        >>> args = {"BM25_filter": True, "query": "machine learning", "bm25_threshold": "1.5"}
        >>> result = await simple_crawl_tool("https://example.com/article", args)
        >>> if result.success:
        ...     print(f"Extracted {len(result.metadata['tables'])} tables")
    """

    # Initialize BM25 filter (will be configured if requested)
    bm25_filter = None

    # Initialize response payload with default values
    response_payload = {
        "success": False,
        "content": "",
        "metadata": {},
        "http_status_code": 0,
        "links": {
            "internal": [],
            "external": []
        }
    }

    # Configure headless browser for crawling
    # Note: verbose=False to prevent stdout pollution in MCP protocol
    browser_config = BrowserConfig(headless=True, verbose=False)

    # Configure BM25 content filter if requested and query is provided
    if args.get("BM25_filter") and args.get("query"):
        bm25_filter = BM25ContentFilter(
            user_query=args.get("query"),
            bm25_threshold=args.get("bm25_threshold", "1.2"),
            language="english",
        )
    

    # Configure markdown generator with content filtering options
    # Reason: Using "cleaned_html" balances content preservation and noise removal
    markdown_generator = DefaultMarkdownGenerator(
        content_source="cleaned_html",  # Balances content quality and noise reduction (vs raw_html)
        options={
            "ignore_links": True,        # Remove hyperlinks for cleaner text extraction
            "escape_html": False,        # Preserve HTML entities as-is
            "include_sup_sub": True,     # Include superscript and subscript elements
        },
        content_filter=bm25_filter if bm25_filter else None
    )
    
    # Configure crawler run settings
    crawler_run_config = CrawlerRunConfig(
        cache_mode=CacheMode.ENABLED,
        exclude_external_links=True,                      # Don't follow external links during crawl
        process_iframes=True,                              # Extract content from iframes
        remove_overlay_elements=True,                      # Remove popups and overlays
        markdown_generator=markdown_generator,
        score_links=True,                                  # Calculate link relevance scores
        check_robots_txt=True,                             # Respect robots.txt rules
        scraping_strategy=LXMLWebScrapingStrategy(),       # Use LXML for fast parsing
       
    )


    
    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            logger.info(f"Performing simple crawl for {url}")
            crawl_result = await crawler.arun(url=url, config=crawler_run_config)
            
            # Populate basic response fields from crawl result
            response_payload["success"] = crawl_result.success
            response_payload["http_status_code"] = crawl_result.status_code

            # Process successful crawl results
            if crawl_result.success:
                logger.info(f"Simple crawl completed successfully for {url}")

                # Extract tables from crawl result (if available)
                extracted_tables = crawl_result.tables if hasattr(crawl_result, 'tables') else []
                
                # Categorize and collect internal links
                internal_links = crawl_result.links.get("internal", [])
                for link in internal_links:
                    response_payload["links"]["internal"].append(link["href"])
                
                # Categorize and collect external links
                external_links = crawl_result.links.get("external", [])
                for link in external_links:
                    response_payload["links"]["external"].append(link["href"])
                
                
                # Clean and format content with table integration and metadata
                cleaned_result = clean_and_format_content(
                    content=crawl_result.markdown.raw_markdown,
                    tables=extracted_tables,
                    include_toc=True,                            # Generate table of contents
                    include_metadata=True                        # Include content statistics
                )
                
                # Populate response with cleaned content and metadata
                response_payload["content"] = cleaned_result['formatted_output']
                response_payload["metadata"] = {
                    "stats": cleaned_result['stats'],
                    "tables": cleaned_result.get('tables', []),  # Structured table dictionaries
                    "url": url,
                    "sections_count": cleaned_result['stats']['total'],
                }
                
                cleaning_summary = get_cleaning_summary(cleaned_result['stats'])
                logger.info(f"Simple crawl completed successfully with cleaning summary: {cleaning_summary}")
                return SingleWebpageCrawlResponse(**response_payload)
            else:
                # Handle crawl failure
                response_payload["error"] = crawl_result.error_message
                logger.error(
                    f"Simple crawl failed for {url} (success={crawl_result.success}): {crawl_result.error_message}"
                )
                return SingleWebpageCrawlResponse(**response_payload)
    except Exception as error:
        # Handle unexpected exceptions during crawling
        error_message = str(error)
        response_payload["error"] = error_message
        logger.error(f"Unexpected error during simple crawl for {url}: {error_message}")
        return SingleWebpageCrawlResponse(**response_payload)