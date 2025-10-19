"""
file: test.py
description: Test file for testing and experimeenting with Crawl4Ai capabilities
"""
import os
from pathlib import Path
import sys
import io
from fastmcp.prompts.prompt import Message,PromptMessage,TextContent
from fastmcp import FastMCP
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

prompt_folder_path = os.path.join(os.path.dirname(__file__), "mcp_components/prompts")


mcp = FastMCP(name="Crawl4AI-MCP")

@mcp.prompt(
            name="summary_tldr_prompt",
            description="Create a concise summary of the content in the url or list of urls provided.",
            tags=["tldr", "summary"],
    
        )
def summary_tldr_prompt(urls: list[str]) -> str:
            """
            create a concise summary of the content in the url or list of urls provided.

            Args:
                urls (list[str]): List of urls to summarize

            Returns:
                str: the formatted prompt
            """
            import re
            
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
@mcp.prompt(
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
@mcp.prompt(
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

async def test():
    try:
        # This also works for direct calls
        result = await single_url_response_prompt.render({
            "url": "https://platform.openai.com/docs/quickstart",
            "task": "What is the quickstart guide for OpenAI?"
        })
        print(result)
    except Exception as e:
        print("Error occured while getting the summary tldr prompt:" + str(e))

if __name__ == "__main__":
    import asyncio
    asyncio.run(test())