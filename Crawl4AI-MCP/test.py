"""
file: test.py
description: Test file for testing and experimeenting with Crawl4Ai capabilities
"""

import asyncio
from mcp_components.tools.functions.deep_crawl import deep_crawl_tool_function

async def main():
    
    result = await deep_crawl_tool_function(
        url="https://langchain-ai.github.io/langgraph/tutorials/get-started/1-build-basic-chatbot/",
        args={}
    )
    print(result)

if __name__ == "__main__":
    asyncio.run(main())

