"""
file: simple_crawl.py
description: Simple crawl tool for Crawl4AI MCP server that returns the content for a given  single url page
"""


#Crawl4AI imports
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig,CacheMode
from crawl4ai.content_filter_strategy import BM25ContentFilter

#Models imports
from models import SingleWebpageCrawlResponse

#Asyncio imports
import asyncio


#add the project root to sys.path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import global logging
from logging_config import get_logger

# Import data cleaning pipeline
from data_cleaning.pipeline import clean_and_format_content,get_cleaning_summary

# Initialize logger for this module
logger = get_logger(__name__)

async def simple_crawl_tool(url:str,use_BM25_filter:bool=False,user_query:str=None,bm25_threshold:float=0.5) ->dict:
    """
    Function to crawl a single url and return cleaned, formatted content with metadata.
    
    Args:
        url (str): The url to crawl
        use_BM25_filter (bool, optional): Whether to use BM25 filter. Defaults to False.
        user_query (str, optional): The user query. Defaults to None.
    
    Returns:
        dict: Response payload containing:
            - success (bool): Whether crawling succeeded
            - content (str): Cleaned and formatted markdown content
            - metadata (dict): Contains stats, tables (list of table dictionaries), url, sections_count
            - http_status_code (int): HTTP response status code
            - error (str): Error message if any
    """

    #return server response payload 
    response_payload={
        "success":False,
        "content":"",
        "metadata":{},
        "http_status_code":0,
        "links":{
            "internal":[],
            "external":[]
        }
    }

    #Initialize browser config for the headless config
    browser_config=BrowserConfig(headless=True,verbose=True)

    #Initialize BM25 filter
    if use_BM25_filter:
        bm_25_filter=BM25ContentFilter(
            user_query=user_query,
            bm25_threshold=bm25_threshold,
            language="english",
        )

    #Initialize markdown generator
    md_generator = DefaultMarkdownGenerator(
        content_source="cleaned_html", #used when u needa balance of contnent preservation and noise removal . raw_html preserves all content
        options={
            "ignore_links": True, #removes all hyper-links from the page
            "escape_html": False, #Turn HTML entities into text (default is often True)
            "include_sup_sub":True, #includes all sup and subscripts from the page
                    
        },
        content_filter=bm_25_filter if use_BM25_filter else None
    )
    
    #Initialize run config
    run_config=CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        exclude_external_links=True,
        process_iframes=True,
        remove_overlay_elements=True,
        markdown_generator=md_generator,  
    )


    
    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            logger.info(f"Crawling {url}")
            result = await crawler.arun(url=url,config=run_config)
            #Populate response payload
            response_payload["success"]=result.success
            response_payload["http_status_code"]=result.status_code

            #Check if crawling was successful
            if result.success:
                logger.info(f"Crawling completed successfully for {url}")

                # Extract tables from crawl result
                
                tables = result.tables if hasattr(result, 'tables') else []
                
                #get internal and external links
                for internal_link in result.links.get("internal",None):
                    response_payload["links"]["internal"].append(internal_link["href"])
                
                for external_link in result.links.get("external",None):
                    response_payload["links"]["external"].append(external_link["href"])
                
                
                # Clean and format content with table integration
                cleaned_result = clean_and_format_content(
                    content=result.markdown.raw_markdown,
                    tables=tables,
                    include_toc=True,
                    include_metadata=True
                )
                
                # Populate response payload
                response_payload["content"] = cleaned_result['formatted_output']
                response_payload["metadata"] = {
                    "stats": cleaned_result['stats'],
                    "tables": cleaned_result.get('tables', []),  # Structured table dictionaries
                    "url": url,
                    "sections_count": cleaned_result['stats']['total'],
                }
                
                logger.info(f"Crawling completed successfully with cleaning summary {get_cleaning_summary(cleaned_result['stats'])}")
                return SingleWebpageCrawlResponse(**response_payload)
            else:
                response_payload["error"] = result.error_message
                logger.error(f"Crawling failed for {url} result.success was {result.success}: {result.error_message}")
                return SingleWebpageCrawlResponse(**response_payload)
    except Exception as e:
        response_payload["error"] = str(e)
        logger.error(f"Crawling failed for {url}: {str(e)}")
        return SingleWebpageCrawlResponse(**response_payload)
    
        


    