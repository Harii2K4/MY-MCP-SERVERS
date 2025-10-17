"""
file: models.py
description: Contains Pydantic model definitions for the Crawl4AI MCP server
"""


from pydantic import BaseModel,Field
from typing import Union,Optional

class SingleWebpageCrawlResponse(BaseModel):
    """
    Response model for a single webpage crawl.
    """
    success: bool =Field(default=False,description="Whether the crawl was successful")
    content: str =Field(default="",description="Cleaned and formatted markdown content")
    metadata: dict =Field(default={},description="Metadata about the crawled webpage")
    http_status_code: Union[int,None] =Field(default=None,description="HTTP status code")
    error: Optional[str] =Field(default="",description="Error message if any from the crawler")
    links: dict =Field(default={},description="Links found on the webpage")

class MultipleWebpagesCrawlResponse(BaseModel):
    """
    Response model for multiple webpages crawl.
    """
    responses: list[SingleWebpageCrawlResponse] =Field(default=[],description="List of responses for each webpage")
    
    number_of_successes: int =Field(default=0,description="Number of successful crawls")
    number_of_failures: int =Field(default=0,description="Number of failed crawls")
    total_number_of_crawls: int =Field(default=0,description="Total number of crawls")
    error: Optional[str] =Field(default="",description="Error message if any from the crawler")