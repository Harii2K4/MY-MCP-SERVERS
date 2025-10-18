"""Deep crawl tool for Crawl4AI MCP server.

This module provides advanced web crawling capabilities with filtering, scoring,
and content relevance features for deep website exploration.
"""

import asyncio
import os
import sys
from typing import Dict, Any, Optional, List

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

# Crawl4AI imports
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.content_scraping_strategy import LXMLWebScrapingStrategy
from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
from crawl4ai.deep_crawling.filters import (
    FilterChain,
    URLPatternFilter,
    DomainFilter,
    ContentTypeFilter,
    SEOFilter,
    ContentRelevanceFilter
)
from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

# util imports
from utils.process_single_crawled_url import process_single_result

# Logging imports
from logging_config import get_logger

# Model imports
from models import MultipleWebpagesCrawlResponse

from concurrent.futures import ProcessPoolExecutor

# Initialize logger for this module
logger = get_logger(__name__)


async def deep_crawl_tool_function(url: str, args: Dict[str, Any]) -> MultipleWebpagesCrawlResponse:
    """Perform deep crawl of a website with advanced filtering and scoring.
    
    Executes a multi-page crawl of a website using Crawl4AI's deep crawling
    capabilities. Supports URL filtering, domain restrictions, content type
    filtering, SEO-based filtering, content relevance scoring, and custom
    URL scoring strategies. Returns cleaned and formatted markdown content
    with extracted tables and metadata.
    
    Args:
        url (str): The starting URL to crawl. Must be a valid HTTP/HTTPS URL.
        args (Dict[str, Any]): Configuration dictionary containing optional keys:
            - url_filter_patterns (List[str]): Regex patterns to filter URLs.
            - domain_filter (Dict): Contains 'allowed_domains' and 'blocked_domains' lists.
            - content_type_filter (List[str]): Allowed content types (e.g., ['text/html']).
            - seo_filter (Dict): Contains 'keywords' list and 'threshold' float (0-1).
            - content_relevance_filter (Dict): Contains 'query' string and 'threshold' float.
            - url_scorer (Dict): Contains 'keywords' list and 'weight' float for scoring.
    
    Returns:
        MultipleWebpagesCrawlResponse: Response object containing:
            - responses (List[SingleWebpageCrawlResponse]): List of responses for each URL.
            - number_of_successes (int): Number of successful crawls.
            - number_of_failures (int): Number of failed crawls.
            - total_number_of_crawls (int): Total number of crawls.
            - error (str, optional): Error message if crawling failed.
    
    Raises:
        Exception: Any exceptions during crawling are caught and returned in the
            error field of the response payload.
    
    Example:
        >>> args = {
        ...     'domain_filter': {'allowed_domains': ['example.com']},
        ...     'seo_filter': {'keywords': ['python', 'tutorial'], 'threshold': 0.6}
        ... }
        >>> response = await deep_crawl_tool('https://example.com', args)
        >>> if response.success:
        ...     print(f"Crawled {len(response.content)} characters")
    """

    # Initialize response list to store results from all URLs
    responses = []

    # Initialize browser configuration for headless mode
    browser_config = BrowserConfig(headless=True, verbose=True)

    # Initialize markdown generator with content cleaning options
    # Reason: Using 'cleaned_html' balances content preservation with noise removal
    markdown_generator = DefaultMarkdownGenerator(
        content_source="cleaned_html",
        options={
            "ignore_links": True,  # Remove all hyperlinks from the page
            "escape_html": False,  # Preserve HTML entities as-is
            "include_sup_sub": True,  # Include superscripts and subscripts
        },
    )

    # Build filter chain from provided arguments
    filter_chain_list = []

    # Add URL pattern filter if patterns are provided
    url_patterns = args.get("url_filter_patterns", [])
    if url_patterns:
        filter_chain_list.append(URLPatternFilter(patterns=url_patterns))

    # Add domain filter to restrict crawling to specific domains
    domain_filter_config = args.get("domain_filter", {})
    if domain_filter_config:
        allowed_domains = domain_filter_config.get("allowed_domains", [])
        blocked_domains = domain_filter_config.get("blocked_domains", [])

        filter_chain_list.append(DomainFilter(
            allowed_domains=allowed_domains if allowed_domains else None,
            blocked_domains=blocked_domains if blocked_domains else None,
        ))
    
    # Add content type filter to only crawl specific content types
    content_types = args.get("content_type_filter", [])
    if content_types:
        filter_chain_list.append(ContentTypeFilter(content_types=content_types))
    
    # Add SEO filter to filter pages based on metadata keywords
    seo_filter_config = args.get("seo_filter", {})
    if seo_filter_config:
        seo_keywords = seo_filter_config.get("keywords", [])
        seo_threshold = seo_filter_config.get("threshold", 0.5)
        
        if seo_keywords:
            filter_chain_list.append(SEOFilter(
                keywords=seo_keywords,
                threshold=seo_threshold
            ))
    
    # Add content relevance filter using BM25 algorithm for content scoring
    content_relevance_config = args.get("content_relevance_filter", {})
    if content_relevance_config:
        relevance_query = content_relevance_config.get("query", [])
        relevance_threshold = content_relevance_config.get("threshold", 0.5)
        
        if relevance_query:
            filter_chain_list.append(ContentRelevanceFilter(
                query=relevance_query,
                threshold=relevance_threshold
            ))
    # Add URL scorer for keyword-based URL prioritization
    url_scorer = None
    url_scorer_config = args.get("url_scorer", {})
    if url_scorer_config:
        scorer_keywords = url_scorer_config.get("keywords", [])
        scorer_weight = url_scorer_config.get("weight", 0.5)
        
        if scorer_keywords:
            url_scorer = KeywordRelevanceScorer(
                keywords=scorer_keywords,
                weight=scorer_weight
            )
        

    # Create filter chain from configured filters
    filter_chain = FilterChain(filters=filter_chain_list) if filter_chain_list else None
    
    if filter_chain:
        # Initialize deep crawl strategy with best-first algorithm
        deep_crawl_strategy = BestFirstCrawlingStrategy(
            include_external=False,
            max_depth=2,
            max_pages=25,
            url_scorer=url_scorer,
            filter_chain=filter_chain
        
        )
    else:
        # Initialize deep crawl strategy with best-first algorithm without filter chain
        deep_crawl_strategy = BestFirstCrawlingStrategy(
            include_external=False,
            max_depth=2,
            max_pages=25,
            url_scorer=url_scorer,
        
        )

    
    # Initialize crawler run configuration
    crawler_run_config = CrawlerRunConfig(
        cache_mode=CacheMode.ENABLED,
        exclude_external_links=True,
        process_iframes=True,
        remove_overlay_elements=True,
        markdown_generator=markdown_generator,
        score_links=True,
        check_robots_txt=True,
        scraping_strategy=LXMLWebScrapingStrategy(),
        stream=False,
        deep_crawl_strategy=deep_crawl_strategy,
       
    )


    
    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            logger.info(f"Starting deep crawl for {url}")
            crawl_results = await crawler.arun(url=url, config=crawler_run_config)
            print(crawl_results)
            url_count=len(crawl_results)
    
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
        logger.error(f"Deep crawl operation failed: {error_message}")
        return MultipleWebpagesCrawlResponse(
            responses=[],
            error=error_message
        )
            
           
    # Calculate success metrics
    successful_responses = [response for response in responses if response.success]
    failed_responses = [response for response in responses if not response.success]
    
    logger.info(
        f"Crawling completed for website {url} "
    )
    
    return MultipleWebpagesCrawlResponse(
        responses=responses,
        number_of_successes=len(successful_responses),
        number_of_failures=len(failed_responses),
        total_number_of_crawls=len(responses),
        error=""
    ) 
    
        


    