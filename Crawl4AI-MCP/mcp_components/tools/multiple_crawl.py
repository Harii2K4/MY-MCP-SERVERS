"""
file: simple_crawl.py
description: Simple crawl tool for Crawl4AI MCP server that returns the content for a given  single url page
"""


#Crawl4AI imports
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import AsyncWebCrawler,BrowserConfig,CrawlerRunConfig,CacheMode
from crawl4ai.content_filter_strategy import BM25ContentFilter
from crawl4ai.models import CrawlResult

#Models imports
from models import SingleWebpageCrawlResponse,MultipleWebpagesCrawlResponse


import asyncio
from typing import List
from concurrent.futures import ProcessPoolExecutor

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

async def multiple_crawl_tool(urls:list[str]) ->dict:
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
    responses=[]
    #Initialize browser config for the headless config
    browser_config=BrowserConfig(headless=True,verbose=True)

    

    #Initialize markdown generator
    md_generator = DefaultMarkdownGenerator(
        content_source="cleaned_html", #used when u needa balance of contnent preservation and noise removal . raw_html preserves all content
        options={
            "ignore_links": True, #removes all hyper-links from the page
            "escape_html": False, #Turn HTML entities into text (default is often True)
            "include_sup_sub":True, #includes all sup and subscripts from the page
                    
        },
        content_filter=None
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
            logger.info(f"Crawling {len(urls)} urls")
            results:List[CrawlResult] = await crawler.arun_many(urls=urls,config=run_config)
            await crawler.close()

            if len(results)<=6:
                for result in results:
                    responses.append(process_single_result(result))
            else:
                try:
                    logger.info("Crawling more than 6 urls, using parallel processing")
                    with ProcessPoolExecutor(max_workers=4) as executor:
                        responses=list(executor.map(process_single_result,results))

                except Exception as e:
                    logger.warning(f"Failed to procces threads in parallel,falling back to serial processing:{str(e)}")
                    for result in results:
                        responses.append(process_single_result(result))
    except Exception as e:
        responses["error"] = str(e)
        logger.error(f"Crawling failed for :{str(e)}")
        return MultipleWebpagesCrawlResponse(
            responses=responses,
            number_of_successes=0,
            number_of_failures=0,
            total_number_of_crawls=0,
            error=str(e)
        )
    logger.info(f"Crawling completed successfully for {len(urls)} urls")
    return MultipleWebpagesCrawlResponse(
        responses=responses,
        number_of_successes=len([response for response in responses if response.success]),
        number_of_failures=len([response for response in responses if not response.success]),
        total_number_of_crawls=len(responses),
        error=""
    )    


       
    
def process_single_result(result:CrawlResult)->SingleWebpageCrawlResponse:
    """
    Function to process a single crawl result and return cleaned, formatted content with metadata For multiple crawl tool.
    
    Args:
        result (CrawlResult): The crawl result to process
    
    Returns:
        SingleWebpageCrawlResponse: Response payload containing:
            - success (bool): Whether crawling succeeded
            - content (str): Cleaned and formatted markdown content
            - metadata (dict): Contains stats, tables (list of table dictionaries), url, sections_count
            - http_status_code (int): HTTP response status code
            - error (str): Error message if any
    """

    #Initialize response payload
    response_payload={
        "success":False,
        "content":"",
        "metadata":{},
        "http_status_code":None,
        "links":{
            "internal":[],
            "external":[]
        }
    }
    if result.success:
        #Populate response payload
        response_payload["success"]=result.success
        response_payload["http_status_code"]=result.status_code

        #Check if crawling was successful
        if result.success:
            logger.info(f"Crawling completed successfully for {result.url}")

            # Extract tables from crawl result
            
            tables = result.tables if hasattr(result, 'tables') else []
            
            #get internal and external links
            for internal_link in result.links.get("internal",None):
                response_payload["links"]["internal"].append(internal_link["href"])
            
            for external_link in result.links.get("external",None):
                response_payload["links"]["external"].append(external_link["href"])
            
            try:
                # Clean and format content with table integration
                cleaned_result = clean_and_format_content(
                    content=result.markdown.raw_markdown,
                    tables=tables,
                    include_toc=True,
                    include_metadata=True
                )
            except Exception as e:
                response_payload["content"]=result.markdown.raw_markdown
                logger.error(f"cleaning markdown response failed for {result.url}: {str(e)}")
                return SingleWebpageCrawlResponse(**response_payload)
                
                
            
            # Populate response payload
            response_payload["content"] = cleaned_result['formatted_output']
            response_payload["metadata"] = {
                "stats": cleaned_result['stats'],
                "tables": cleaned_result.get('tables', []),  # Structured table dictionaries
                "url": result.url,
                "sections_count": cleaned_result['stats']['total'],
            }
            return SingleWebpageCrawlResponse(**response_payload)
    else:
        response_payload["error"]=result.error_message
        response_payload["http_status_code"]=result.status_code
        return SingleWebpageCrawlResponse(**response_payload)
