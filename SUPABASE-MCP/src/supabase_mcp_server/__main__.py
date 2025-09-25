"""
Main entry point for the Supabase MCP server.
"""
import os
import sys
import argparse
from dotenv import load_dotenv

from server import create_server


def main():
    """
    Main entry point for the Supabase MCP server.
    """
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Supabase MCP Server")
    parser.add_argument(
        "--env-file",
        type=str,
        default=".env",
        help="Path to the .env file (default: .env)"
    )
    args = parser.parse_args()
    
    # Load environment variables from .env file
    load_dotenv(args.env_file)
    
    # Check for required environment variables
    required_env_vars = ["SUPABASE_URL", "SUPABASE_SERVICE_KEY"]
    missing_vars = [var for var in required_env_vars if not os.environ.get(var)]
    
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file or environment.")
        sys.exit(1)
    
    # Create and run the MCP server
    server = create_server()
    print(f"Starting Supabase MCP Server...")
    server.run()
    print("Supabase MCP Server started successfully.")


if __name__ == "__main__":
    main()
