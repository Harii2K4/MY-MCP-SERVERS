#!/usr/bin/env python
"""
Crawl4AI MCP Server - Web Content Extraction & Processing

Critical MCP Configuration:
- All logging MUST go to stderr (not stdout)
- Only JSON-RPC messages on stdout
- UTF-8 encoding for Windows compatibility
"""
import sys
import io
import os
from pathlib import Path
import re
# Force UTF-8 encoding for Windows compatibility
# Prevents 'charmap' codec errors with Unicode characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

#Import fastmcp
from fastmcp import FastMCP
from fastmcp.prompts.prompt import Message,PromptMessage,TextContent

#tool imports
from mcp_components.tools.simple_crawl import simple_crawl_tool_function
from mcp_components.tools.multiple_crawl import multiple_crawl_tool_function

#prompt folder path
prompt_folder_path = os.path.join(os.path.dirname(__file__), "mcp_components/prompts")

# Import the SingleWebpageCrawlResponse model
from models import SingleWebpageCrawlResponse,MultipleWebpagesCrawlResponse


class Crawl4AIMCPServer:
    def __init__(self, name="Crawl4AI MCP Server"):
        self.mcp = FastMCP(
            name=name,
            instructions="""
# Crawl4AI MCP Server - Web Content Extraction & Processing

## Overview
This MCP server provides advanced web crawling capabilities powered by Crawl4AI. It extracts, cleans, and formats web content into structured markdown with comprehensive metadata.

## Core Capabilities
1. **Single Page Crawling**: Extract content from individual web pages with optional BM25 filtering
2. **Batch Crawling**: Crawl multiple URLs concurrently with parallel processing
3. **Content Cleaning**: Automatic markdown formatting, table enhancement, and noise removal
4. **Smart Extraction**: Extract tables, links, and metadata with categorization

## When to Use This Server

### Use crawl_webpage when:
- You need to extract content from a **single URL**
- You want **targeted content extraction** using BM25 search filtering
- You need **detailed metadata** about a specific page (tables, links, statistics)
- You're building a knowledge base from individual articles or documentation pages
- You need to **filter content** based on relevance to a search query

### Use crawl_multiple_webpages when:
- You have a **list of URLs** (2 or more) to crawl at once
- You want **concurrent/parallel processing** for efficiency
- You're scraping multiple pages from the same domain or related content
- You need **batch processing** with aggregated success/failure metrics
- You're building datasets or archives from multiple sources

## Tool Selection Guide

**Question to Ask**: "How many URLs do I need to process?"
- **1 URL** → Use `crawl_webpage`
- **2+ URLs** → Use `crawl_multiple_webpages`

**Question to Ask**: "Do I need content filtering?"
- **Yes, filter by search query** → Use `crawl_webpage` with BM25_filter
- **No, just extract everything** → Use either tool depending on URL count

## Output Format
All tools return:
- **Cleaned Markdown Content**: Formatted text with enhanced tables
- **Structured Metadata**: Statistics, table data, section counts
- **Link Categorization**: Internal vs external links
- **HTTP Status Codes**: For debugging and validation
- **Error Messages**: Detailed error information when crawls fail

## Best Practices
1. Always validate URLs before crawling (must be valid HTTP/HTTPS)
2. Use BM25 filtering when you need focused content extraction
3. For large batches (>6 URLs), multiple_crawl automatically uses parallel processing
4. Check the `success` field in responses before processing content
5. Review the `stats` metadata to understand content structure
6. Use internal/external link categorization for building sitemaps or crawl strategies

## Example Use Cases

### Research & Knowledge Extraction
- Extract research papers, documentation, or articles
- Build knowledge bases from web sources
- Create summaries from specific sections using BM25 filtering

### Data Collection & Archiving
- Archive website content for analysis
- Build datasets from multiple web sources
- Monitor content changes over time

### Content Analysis
- Extract tables from financial reports or data pages
- Analyze link structures for SEO
- Extract structured data from unstructured web pages

## Technical Notes
- Uses headless browser for JavaScript rendering
- Respects robots.txt by default
- Processes iframes and removes overlay elements
- Caching enabled for performance
- Comprehensive error handling and logging
"""
        )
        self.register_tools()
        self.register_prompts()

    def register_tools(self):
        """
        Register all MCP tools for the Crawl4AI server.
        
        This method registers two core web crawling tools:
        1. crawl_webpage - Single page crawling with optional BM25 filtering
        2. crawl_multiple_webpages - Batch crawling with parallel processing
        
        Each tool is configured with:
        - Output schema validation using Pydantic models
        - Tags for discoverability
        - Annotations for metadata and hints
        - Comprehensive error handling
        """

        @self.mcp.tool(
            name="crawl_webpage",
            output_schema=SingleWebpageCrawlResponse.model_json_schema(),
            tags=["webpage_crawler", "web search"],
            enabled=True,
            annotations={
                "title": "Crawl a single webpage",
                "readOnlyHint": True,
                "openWorldHint": True,
            }

        )
        async def crawl_webpage(url: str, args: dict={}) -> SingleWebpageCrawlResponse:
            """
            Crawl and extract content from a single webpage with optional BM25 content filtering.

            ## When to Use This Tool
            Use this tool when you need to:
            - Extract content from **ONE specific URL**
            - Filter content based on a **search query** (BM25 ranking)
            - Get detailed **metadata** about a single page (tables, links, statistics)
            - Extract structured data like **tables** from a webpage
            - Analyze a single article, documentation page, or blog post
            - Need **focused content extraction** based on relevance to a topic

            ## Parameters

            ### url (str, required)
            - The target webpage URL to crawl
            - Must be a valid HTTP or HTTPS URL
            - Examples: "https://example.com", "https://docs.python.org/3/library/asyncio.html"

            ### args (dict, optional)
            Configuration dictionary with the following optional keys:

            #### BM25_filter (bool, default: False)
            - Enable BM25 content filtering to extract only relevant sections
            - **When to use**: You want content related to a specific topic/query
            - **Example**: Extracting "pricing" sections from a product page
            - Requires the `query` parameter to be set

            #### query (str, required if BM25_filter=True)
            - The search query for BM25 content filtering
            - Content sections are ranked by relevance to this query
            - **Examples**: "machine learning", "installation guide", "API reference"
            - **Tip**: Use specific terms for better filtering results

            #### bm25_threshold (str, default: "1.2")
            - Minimum BM25 relevance score for content inclusion
            - Higher values = more strict filtering (only highly relevant content)
            - Lower values = more lenient filtering (include somewhat relevant content)
            - **Range**: Typically between "0.5" (lenient) to "2.0" (strict)
            - **Default "1.2"** provides balanced filtering

            ## Returns

            ### SingleWebpageCrawlResponse
            A structured response object containing:

            #### success (bool)
            - `True` if crawl completed successfully
            - `False` if any errors occurred

            #### content (str)
            - The extracted and cleaned markdown content
            - Includes enhanced tables with metadata comments
            - Formatted with proper headings and structure
            - Empty string if crawl failed

            #### metadata (dict)
            Detailed crawl metadata:
            - **stats**: Content statistics (sections, words, headings, tables formatted, etc.)
            - **tables**: List of extracted table dictionaries with headers, rows, and metadata
            - **url**: The crawled URL (for reference)
            - **sections_count**: Total number of content sections extracted

            #### http_status_code (int)
            - HTTP response status code (200, 404, 500, etc.)
            - Use to validate successful HTTP requests

            #### links (dict)
            Categorized links found on the page:
            - **internal**: List of internal links (same domain)
            - **external**: List of external links (different domains)
            - Useful for sitemap generation or further crawling

            #### error (str, optional)
            - Error message if crawl failed
            - Contains detailed exception information
            - Empty or null if successful

            ## Usage Examples

            ### Example 1: Simple crawl without filtering
            ```python
            result = await crawl_webpage(
                url="https://example.com/article",
                args={}
            )
            if result.success:
                print(result.content)  # Full article content
                print(f"Found {len(result.metadata['tables'])} tables")
            ```

            ### Example 2: Crawl with BM25 filtering
            ```python
            result = await crawl_webpage(
                url="https://docs.python.org/3/library/asyncio.html",
                args={
                    "BM25_filter": True,
                    "query": "event loop",
                    "bm25_threshold": "1.5"
                }
            )
            # Returns only sections relevant to "event loop"
            ```

            ### Example 3: Extract tables from a data page
            ```python
            result = await crawl_webpage(
                url="https://example.com/financial-report",
                args={}
            )
            if result.success:
                for table in result.metadata['tables']:
                    print(f"Table: {table['caption']}")
                    print(f"Rows: {table['metadata']['row_count']}")
            ```

            ## When NOT to Use This Tool
            - **Multiple URLs**: Use `crawl_multiple_webpages` instead for efficiency
            - **JavaScript-heavy SPAs**: Some dynamic content may not render fully
            - **Login-required pages**: This tool doesn't handle authentication
            - **Rate-limited APIs**: May trigger rate limits on repeated calls

            ## Tips for Best Results
            1. **Use BM25 filtering** for large pages to extract relevant sections only
            2. **Set appropriate thresholds**: Start with default "1.2" and adjust based on results
            3. **Check the success field** before processing content
            4. **Review metadata stats** to understand content structure
            5. **Use specific queries** for better BM25 filtering (e.g., "Python async" vs "async")
            6. **Handle errors gracefully** by checking the error field

            ## Error Handling
            The tool catches all exceptions and returns them in the `error` field:
            - Network errors (timeouts, DNS failures)
            - HTTP errors (404, 500, etc.)
            - Parsing errors (malformed HTML)
            - BM25 filtering errors (invalid query parameters)

            Always check `result.success` before processing the response.
            """

            try:
                return await simple_crawl_tool_function(url, args)
            except Exception as e:
                return SingleWebpageCrawlResponse(
                    success=False,
                    error=str(e)
                )
              

        @self.mcp.tool(
            name="crawl_multiple_webpages",
            output_schema=MultipleWebpagesCrawlResponse.model_json_schema(),
            tags=["website crawler", "web search"],
            enabled=True,
            annotations={
                "title": "Crawl multiple webpages",
                "readOnlyHint": True,
                "openWorldHint": True,
            }
        )
        async def crawl_multiple_webpages(urls: list[str]) -> MultipleWebpagesCrawlResponse:
            """
            Crawl multiple webpages concurrently with automatic parallel processing for large batches.

            ## When to Use This Tool
            Use this tool when you need to:
            - Crawl **2 or more URLs** at once
            - Process multiple pages from the same domain or related sources
            - Build datasets or archives from multiple web sources
            - Get **batch processing efficiency** with concurrent crawling
            - Collect content from a list of URLs for analysis or storage
            - Monitor multiple pages simultaneously

            ## Key Features
            - **Concurrent Crawling**: All URLs are crawled simultaneously for maximum efficiency
            - **Automatic Parallel Processing**: Uses 4 worker processes for batches > 6 URLs
            - **Fallback Handling**: Automatically falls back to serial processing if parallel fails
            - **Individual Results**: Each URL gets its own response object with full metadata
            - **Aggregate Metrics**: Returns success/failure counts for the entire batch

            ## Performance Characteristics
            - **1-6 URLs**: Serial processing (simple and sufficient)
            - **7+ URLs**: Parallel processing with 4 workers (optimal performance)
            - **Typical Speed**: ~2-5 seconds per URL (varies by page complexity)
            - **Concurrent Limit**: Respects browser connection limits

            ## Parameters

            ### urls (list[str], required)
            - List of webpage URLs to crawl
            - Each URL must be a valid HTTP or HTTPS URL
            - **Minimum**: 1 URL (though single URL should use `crawl_webpage`)
            - **Maximum**: No hard limit, but consider system resources for very large batches
            - **Examples**:
              ```python
              ["https://example.com/page1", "https://example.com/page2"]
              ["https://docs.python.org/3/library/asyncio.html",
               "https://docs.python.org/3/library/threading.html"]
              ```

            ### args (dict, optional)
            - Currently not used but reserved for future features
            - Pass empty dict `{}` for now
            - Future: May support batch-level BM25 filtering, rate limiting, etc.

            ## Returns

            ### MultipleWebpagesCrawlResponse
            A structured response object containing:

            #### responses (list[SingleWebpageCrawlResponse])
            - List of individual crawl results, one per URL
            - Each response has the same structure as `crawl_webpage` output:
              - success (bool): Whether this specific URL crawl succeeded
              - content (str): Cleaned markdown content
              - metadata (dict): Stats, tables, URL, sections_count
              - http_status_code (int): HTTP response code
              - links (dict): Internal and external links
              - error (str): Error message if failed
            - **Order preserved**: Results match the input URL order

            #### number_of_successes (int)
            - Count of URLs that crawled successfully
            - Use to calculate success rate: `successes / total`

            #### number_of_failures (int)
            - Count of URLs that failed to crawl
            - Includes network errors, HTTP errors, parsing errors

            #### total_number_of_crawls (int)
            - Total number of URLs processed
            - Should equal `len(urls)` in most cases

            #### error (str)
            - Overall operation error (e.g., crawler initialization failed)
            - Empty string if batch operation succeeded
            - Individual URL errors are in each response's error field

            ## Usage Examples

            ### Example 1: Basic batch crawl
            ```python
            urls = [
                "https://example.com/blog/post1",
                "https://example.com/blog/post2",
                "https://example.com/blog/post3"
            ]
            result = await crawl_multiple_webpages(urls=urls)

            print(f"Success rate: {result.number_of_successes}/{result.total_number_of_crawls}")

            for i, response in enumerate(result.responses):
                if response.success:
                    print(f"URL {i+1}: {len(response.content)} chars extracted")
                else:
                    print(f"URL {i+1}: Failed - {response.error}")
            ```

            ## Performance Tips

            ### For Large Batches (>20 URLs)
            1. **Break into chunks**: Process 20-50 URLs at a time to manage memory
            2. **Monitor success rates**: High failure rates may indicate rate limiting
            3. **Add delays between batches**: Some sites may rate limit concurrent requests

            ### For Best Results
            1. **Group related URLs**: Crawl pages from the same domain together
            2. **Validate URLs first**: Check URL format before crawling
            3. **Handle partial failures**: Don't discard entire batch if some URLs fail
            4. **Check HTTP status codes**: 404s and 500s are captured in responses
            5. **Review error patterns**: Similar errors across URLs may indicate systemic issues

            ## When NOT to Use This Tool
            - **Single URL**: Use `crawl_webpage` for better error messages and simpler API
            - **Need BM25 filtering**: Currently not supported in batch mode (use single crawl)
            - **Real-time processing**: Batch processing has overhead; may not suit real-time needs

            ## Error Handling

            ### Batch-Level Errors
            - Crawler initialization failures
            - System resource exhaustion
            - Returned in the top-level `error` field

            ### URL-Level Errors
            - Network timeouts
            - HTTP errors (404, 500, etc.)
            - Parsing errors
            - Returned in each response's `error` field

            """

            try:
                return await multiple_crawl_tool_function(urls)
            except Exception as e:
                return MultipleWebpagesCrawlResponse(
                    error=str(e)
                )
    
    def register_prompts(self):
        """
        Register prompts for the MCP server.
        """
         
        @self.mcp.prompt(
            name="summary_tldr_prompt",
            description="Create a concise summary of the content in the url or list of urls provided.",
            tags=["tldr", "summary"],
    
        )
        def summary_tldr_prompt(urls: list[str]) -> PromptMessage:
            """
            create a concise summary of the content in the url or list of urls provided.

            Args:
                urls (list[str]): List of urls to summarize

            Returns:
                PromptMessage: the formatted prompt message
            """
           
            
            try:
                #return the raw text of the prompt
                summary_tldr_prompt_raw_text = Path(os.path.join(prompt_folder_path, "url_summary_tldr_prompt.xml")).read_text()

                # Use regex to safely replace only the parameter placeholders
                # This avoids issues with .format() trying to replace all {} in the XML
                urls_str = ", ".join(urls)
                url_count_str = str(len(urls))
                
                # Replace {URLS} and {URL_COUNT} with actual values
                formatted_prompt = re.sub(r'\{URLS\}', urls_str, summary_tldr_prompt_raw_text)
                formatted_prompt = re.sub(r'\{URL_COUNT\}', url_count_str, formatted_prompt)

                prompt_message = PromptMessage(
                    role="user",
                    content=TextContent(type="text", text=formatted_prompt)
                )

                return prompt_message
            except Exception as e:
                raise RuntimeError(f"Error loading summary tldr prompt: {str(e)}")
        @self.mcp.prompt(
            name="single_url_response_prompt",
            description="Creates a comprehensive report response for a single url based on the task provided.",
            tags=["research", "response"],
        )
        def single_url_response_prompt(url: str,task: str) -> PromptMessage:
            """
            Creates a comprehensive report response for a single url based on the task provided.

            Args:
                url (str): The url to create a report response for

            Returns:
                PromptMessage: the formatted prompt message
            """
            import re
            
            try:
                #return the raw text of the prompt
                single_url_response_prompt_raw_text = Path(os.path.join(prompt_folder_path, "simple_crawl_research_prompt.xml")).read_text()

                # Use regex to safely replace only the parameter placeholders 
                # Replace {URLS} and {URL_COUNT} with actual values
                formatted_prompt = re.sub(r'\{URL\}', url, single_url_response_prompt_raw_text)
                formatted_prompt = re.sub(r'\{TASK\}', task, formatted_prompt)

                prompt_message = PromptMessage(
                    role="user",
                    content=TextContent(type="text", text=formatted_prompt)
                )

                return prompt_message
            except Exception as e:
                raise RuntimeError(f"Error loading single url research prompt: {str(e)}")
        @self.mcp.prompt(
            name="multiple_source_research_prompt",
            description="Creates a comprehensive report response for multiple urls based on the task provided.",
            tags=["research", "response","multiple_source"],
        )
        def multiple_source_research_prompt(urls: list[str],task: str) -> PromptMessage:
            """
            Creates a comprehensive report response for multiple urls based on the task provided.

            Args:
                urls (list[str]): The urls to create a report response for

            Returns:
                PromptMessage: the formatted prompt message
            """
            import re
            
            try:
                #return the raw text of the prompt
                multiple_source_research_prompt_raw_text = Path(os.path.join(prompt_folder_path, "multi_source_research_prompt.xml")).read_text()

                # Use regex to safely replace only the parameter placeholders
                urls_str = ", ".join(urls)
                
                
                # Replace {URLS} and {URL_COUNT} with actual values
                formatted_prompt = re.sub(r'\{URLS\}', urls_str, multiple_source_research_prompt_raw_text)
                formatted_prompt = re.sub(r'\{TASK\}', task, formatted_prompt)

                prompt_message = PromptMessage(
                    role="user",
                    content=TextContent(type="text", text=formatted_prompt)
                )

                return prompt_message
            except Exception as e:
                raise RuntimeError(f"Error loading multiple source research prompt: {str(e)}")

    def run(self):
        """
        Run the MCP server.
        """
        self.mcp.run(
            transport="stdio",
            log_level="info"
        )
if __name__ == "__main__":
    server = Crawl4AIMCPServer()
    server.run()
