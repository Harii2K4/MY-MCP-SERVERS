"""
Error handling utilities for the Supabase MCP server.
"""
from typing import Dict, Any, Optional


class SupabaseError(Exception):
    """Base exception for Supabase MCP server errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class ConnectionError(SupabaseError):
    """Exception raised for Supabase connection errors."""
    pass


class AuthenticationError(SupabaseError):
    """Exception raised for authentication errors."""
    pass


class QueryError(SupabaseError):
    """Exception raised for database query errors."""
    pass


class ValidationError(SupabaseError):
    """Exception raised for input validation errors."""
    pass


def format_error_response(error: Exception) -> Dict[str, Any]:
    """
    Format an exception as a standardized error response.
    
    Args:
        error: The exception to format.
    
    Returns:
        A dictionary containing error details.
    """
    if isinstance(error, SupabaseError):
        response = {
            "status": "error",
            "message": error.message,
            "error_type": error.__class__.__name__
        }
        if error.details:
            response["details"] = error.details
        return response
    else:
        return {
            "status": "error",
            "message": str(error),
            "error_type": error.__class__.__name__
        }
