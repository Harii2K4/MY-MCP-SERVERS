"""
Multiple Crawl Tool for Crawl4AI MCP Server.

This module provides functionality to crawl multiple URLs concurrently,
process the results with data cleaning, and return formatted content with metadata.
Supports parallel processing for large batches (>6 URLs) to improve performance.
"""


# Crawl4AI imports
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig,CacheMode
from crawl4ai.models import CrawlResult
from crawl4ai.content_scraping_strategy import LXMLWebScrapingStrategy

# Models imports
from models import MultipleWebpagesCrawlResponse


from typing import List
from concurrent.futures import ProcessPoolExecutor

# Add the project root to sys.path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import global logging
from logging_config import get_logger

#import utils
from utils.process_single_crawled_url import process_single_result

# Initialize logger for this module
logger = get_logger(__name__)

async def multiple_crawl_tool_function(urls: list[str]) -> dict:
    """
    Crawl multiple URLs concurrently and return cleaned, formatted content with metadata.
    
    This function crawls a list of URLs using Crawl4AI's async capabilities. For batches
    with more than 6 URLs, it uses parallel processing to improve performance. Each result
    is processed through a data cleaning pipeline that formats markdown, enhances tables,
    and extracts metadata.
    
    Args:
        urls (list[str]): List of URLs to crawl. Each URL should be a valid HTTP/HTTPS URL.
    
    Returns:
        MultipleWebpagesCrawlResponse: Response object containing:
            - responses (list[SingleWebpageCrawlResponse]): List of individual crawl results
            - number_of_successes (int): Count of successful crawls
            - number_of_failures (int): Count of failed crawls
            - total_number_of_crawls (int): Total number of URLs processed
            - error (str): Error message if the entire operation failed
    
    Raises:
        Exception: If the crawler initialization or execution fails completely.
    
    Example:
        >>> urls = ["https://example.com", "https://example.org"]
        >>> result = await multiple_crawl_tool(urls)
        >>> print(f"Success rate: {result.number_of_successes}/{result.total_number_of_crawls}")
    
    Note:
        - Uses ProcessPoolExecutor with 4 workers for batches > 6 URLs
        - Falls back to serial processing if parallel processing fails
        - Each URL result includes cleaned markdown, metadata, and link information
    """

    # Initialize response list to store results from all URLs
    responses = []
    
    # Configure browser to run in headless mode
    # Note: verbose=False to prevent stdout pollution in MCP protocol
    browser_config = BrowserConfig(headless=True, verbose=False)

    

    # Configure markdown generator with content preservation settings
    md_generator = DefaultMarkdownGenerator(
        content_source="cleaned_html",  # Balance between content preservation and noise removal
        options={
            "ignore_links": True,  # Remove all hyperlinks from the page
            "escape_html": False,  # Preserve HTML entities as-is
            "include_sup_sub": True,  # Include superscripts and subscripts
                    
        },
        content_filter=None
    )
    
    # Configure crawler run settings with optimizations and filters
    run_config = CrawlerRunConfig(
        cache_mode=CacheMode.ENABLED,
        exclude_external_links=True,
        process_iframes=True,
        remove_overlay_elements=True,
        markdown_generator=md_generator,  
        score_links=True,
        check_robots_txt=True,
        scraping_strategy=LXMLWebScrapingStrategy(),
       
    )
    


    
    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            url_count = len(urls)
            logger.info(f"Multiple crawl started for {url_count} URLs")
            
            # Execute concurrent crawling for all URLs
            crawl_results: List[CrawlResult] = await crawler.arun_many(urls=urls, config=run_config)
            await crawler.close()

            # Process results: use serial processing for small batches, parallel for large batches
            if url_count <= 6:
                # Serial processing for small batches (simpler and sufficient)
                for crawl_result in crawl_results:
                    responses.append(process_single_result(crawl_result))
            else:
                # Parallel processing for large batches (better performance)
                try:
                    logger.info(f"Using parallel processing with 4 workers for {url_count} URLs")
                    with ProcessPoolExecutor(max_workers=4) as executor:
                        responses = list(executor.map(process_single_result, crawl_results))
                except Exception as parallel_error:
                    logger.warning(
                        f"Parallel processing failed, falling back to serial processing: {str(parallel_error)}"
                    )
                    # Fallback to serial processing if parallel execution fails
                    for crawl_result in crawl_results:
                        responses.append(process_single_result(crawl_result))
    except Exception as crawl_error:
        error_message = str(crawl_error)
        logger.error(f"Multiple crawl operation failed: {error_message}")
        return MultipleWebpagesCrawlResponse(
            responses=[],
            number_of_successes=0,
            number_of_failures=len(urls),
            total_number_of_crawls=len(urls),
            error=error_message
        )
    
    # Calculate success metrics
    successful_responses = [response for response in responses if response.success]
    failed_responses = [response for response in responses if not response.success]
    
    logger.info(
        f"Crawling completed: {len(successful_responses)}/{len(responses)} successful, "
        f"{len(failed_responses)} failed"
    )
    
    return MultipleWebpagesCrawlResponse(
        responses=responses,
        number_of_successes=len(successful_responses),
        number_of_failures=len(failed_responses),
        total_number_of_crawls=len(responses),
        error=""
    )    


       
    

