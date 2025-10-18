#add the project root to sys.path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

#Crawl4AI imports
from crawl4ai.models import CrawlResult

#Models imports
from models import SingleWebpageCrawlResponse

#Logging imports
from logging_config import get_logger

#Initialize logger for this module
logger = get_logger(__name__)

#Data cleaning imports
from data_cleaning.pipeline import clean_and_format_content


def process_single_result(result: CrawlResult) -> SingleWebpageCrawlResponse:
    """
    Process a single crawl result and return cleaned, formatted content with metadata.
    
    This function takes a raw crawl result from Crawl4AI, extracts tables and links,
    runs the content through the data cleaning pipeline, and formats the output into
    a structured response object suitable for MCP server responses.
    
    Args:
        result (CrawlResult): Raw crawl result from Crawl4AI containing:
            - success (bool): Whether the crawl succeeded
            - url (str): The crawled URL
            - markdown (object): Raw markdown content
            - tables (list): Extracted table data
            - links (dict): Internal and external links
            - status_code (int): HTTP status code
            - error_message (str): Error message if failed
    
    Returns:
        SingleWebpageCrawlResponse: Structured response containing:
            - success (bool): Whether processing succeeded
            - content (str): Cleaned and formatted markdown content
            - metadata (dict): Stats, tables, URL, and section counts
            - http_status_code (int): HTTP response status code
            - links (dict): Internal and external links
            - error (str): Error message if processing failed
    
    Example:
        >>> crawl_result = await crawler.arun(url="https://example.com")
        >>> response = process_single_result(crawl_result)
        >>> print(response.content)  # Cleaned markdown content
    
    Note:
        - Falls back to raw markdown if cleaning pipeline fails
        - Extracts internal/external links separately
        - Preserves HTTP status codes for debugging
        - Returns error information for failed crawls
    """

    # Initialize response payload with default values
    response_payload = {
        "success": False,
        "content": "",
        "metadata": {},
        "http_status_code": None,
        "links": {
            "internal": [],
            "external": []
        }
    }
    
    # Handle successful crawl results
    if result.success:
        response_payload["success"] = result.success
        response_payload["http_status_code"] = result.status_code
        
        logger.info(f"Processing successful crawl result for {result.url}")

        # Extract tables from crawl result (may not always be present)
        extracted_tables = result.tables if hasattr(result, 'tables') else []
        
        # Extract internal and external links
        internal_links = result.links.get("internal", []) or []
        external_links = result.links.get("external", []) or []
        
        response_payload["links"]["internal"] = [link["href"] for link in internal_links]
        response_payload["links"]["external"] = [link["href"] for link in external_links]

        #extract score if in metadata
        if hasattr(result.metadata,"score") and result.metadata.get("score") is not None:
            response_payload["metadata"]["score"] = result.metadata.get("score")
        
        # Apply data cleaning and formatting pipeline
        try:
            cleaned_result = clean_and_format_content(
                content=result.markdown.raw_markdown,
                tables=extracted_tables,
                include_toc=True,
                include_metadata=True
            )
            
            # Populate response with cleaned content and metadata
            response_payload["content"] = cleaned_result['formatted_output']
            response_payload["metadata"] = {
                "stats": cleaned_result['stats'],
                "tables": cleaned_result.get('tables', []),  # Structured table dictionaries
                "url": result.url,
                "sections_count": cleaned_result['stats']['total'],
            }
            
        except Exception as cleaning_error:
            # Fallback to raw markdown if cleaning fails
            response_payload["content"] = result.markdown.raw_markdown
            logger.error(f"Cleaning markdown failed for {result.url}: {str(cleaning_error)}")
        
        return SingleWebpageCrawlResponse(**response_payload)
    
    # Handle failed crawl results
    else:
        response_payload["error"] = result.error_message
        response_payload["http_status_code"] = result.status_code
        logger.warning(f"Crawl failed for {result.url}: {result.error_message}")
        return SingleWebpageCrawlResponse(**response_payload)