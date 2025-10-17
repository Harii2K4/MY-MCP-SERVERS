"""
file: test.py
description: Test file for testing and experimeenting with Crawl4Ai capabilities
"""

import asyncio
import json
from models import SingleWebpageCrawlResponse
from mcp_components.tools.simple_crawl import simple_crawl_tool
import sys
from pathlib import Path


# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


async def main():
    response_payload:SingleWebpageCrawlResponse=await simple_crawl_tool("https://trends.builtwith.com/websitelist/Responsive-Tables")
    print(response_payload.model_dump()["metadata"])

if __name__ == "__main__":
    asyncio.run(main())
    
