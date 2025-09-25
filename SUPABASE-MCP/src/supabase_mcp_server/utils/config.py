"""
Configuration management for the Supabase MCP server.
"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class SupabaseConfig(BaseModel):
    """
    Configuration for Supabase connection.
    """
    url: str = Field(..., description="Supabase project URL")
    service_key: str = Field(..., description="Supabase service role key")
    schema: str = Field(default="public", description="Database schema to use")
    timeout: int = Field(default=30, description="Connection timeout in seconds")


class ServerConfig(BaseModel):
    """
    Configuration for the MCP server.
    """
    name: str = Field(default="Supabase MCP Server", description="Name of the MCP server")
    log_level: str = Field(default="INFO", description="Logging level")
    supabase: SupabaseConfig = Field(..., description="Supabase configuration")


def load_config_from_env(env_vars: Dict[str, Any]) -> ServerConfig:
    """
    Load server configuration from environment variables.
    
    Args:
        env_vars: Dictionary of environment variables.
    
    Returns:
        Server configuration object.
    """
    supabase_config = SupabaseConfig(
        url=env_vars.get("SUPABASE_URL", ""),
        service_key=env_vars.get("SUPABASE_SERVICE_KEY", ""),
        schema=env_vars.get("SUPABASE_SCHEMA", "public"),
        timeout=int(env_vars.get("SUPABASE_TIMEOUT", "30"))
    )
    
    server_config = ServerConfig(
        name=env_vars.get("MCP_SERVER_NAME", "Supabase MCP Server"),
        log_level=env_vars.get("LOG_LEVEL", "INFO"),
        supabase=supabase_config
    )
    
    return server_config
