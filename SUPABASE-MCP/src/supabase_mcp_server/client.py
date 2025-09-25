"""
Supabase client wrapper for the MCP server.
Handles connection management and authentication.
"""
import os
from typing import Optional
from supabase import create_client, Client
from supabase.client import ClientOptions
from dotenv import load_dotenv
load_dotenv()

class SupabaseClientManager:
    """
    A wrapper around the Supabase client to manage connections and authentication.
    """
    
    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        """
        Initialize the Supabase client manager.
        
        Args:
            url: Supabase project URL. If not provided, will be read from environment variable.
            key: Supabase service role key. If not provided, will be read from environment variable.
        """
        self.url = url or os.environ.get("SUPABASE_URL")
        self.key = key or os.environ.get("SUPABASE_SERVICE_KEY")
        
        if not self.url or not self.key:
            raise ValueError(
                "Supabase URL and service key must be provided either as arguments "
                "or as environment variables (SUPABASE_URL, SUPABASE_SERVICE_KEY)"
            )
        
        self._client = None
    
    @property
    def client(self) -> Client:
        """
        Get the Supabase client instance, creating it if it doesn't exist.
        
        Returns:
            The Supabase client instance.
        """
        if self._client is None:
            self._client = create_client(
                self.url,
                self.key,
                options=ClientOptions(
                    postgrest_client_timeout=30,  # 30 seconds timeout
                    storage_client_timeout=60,    # 60 seconds timeout for storage operations
                    schema="public"               # Default schema
                )
            )
        return self._client
    
    def reset_client(self) -> None:
        """
        Reset the client connection.
        """
        self._client = None


# Create a default client manager instance
client_manager = SupabaseClientManager()

