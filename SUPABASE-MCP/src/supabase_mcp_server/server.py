"""
Main MCP server implementation for Supabase integration.
"""
import os
from typing import Dict, List, Any, Optional, Union, TypedDict
from pydantic import BaseModel, Field

from mcp.server.fastmcp import FastMCP
from client import client_manager


class SupabaseMCPServer:
    """
    MCP server for Supabase database operations.
    """
    
    def __init__(self, name: str = "Supabase MCP Server"):
        """
        Initialize the Supabase MCP server.
        
        Args:
            name: Name of the MCP server.
        """
        self.mcp = FastMCP(name)
        self._register_tools()
    
    def _register_tools(self) -> None:
        """
        Register all MCP tools for Supabase operations.
        """
        # Register database operation tools
        self._register_read_tool()
        self._register_create_tool()
        self._register_update_tool()
        self._register_delete_tool()
    
    def _register_read_tool(self) -> None:
        """
        Register the tool for reading data from Supabase tables.
        """
        @self.mcp.tool()
        def read_table_rows(
            table_name: str,
            columns: str = "*",
            filters: Optional[Dict[str, Any]] = None,
            limit: Optional[int] = None,
            order_by: Optional[str] = None,
            order_direction: Optional[str] = None
        ) -> List[Dict[str, Any]]:
            """
            Read rows from a Supabase table with optional filtering, sorting, and pagination.
            
            Args:
                table_name: The name of the table to read from.
                columns: The columns to select, default is "*" for all columns.
                         Can use Postgres syntax like "id, name, created_at".
                filters: Optional dictionary of column-value pairs to filter the results.
                         Example: {"status": "active", "age": 25}
                limit: Optional maximum number of rows to return.
                order_by: Optional column name to order results by.
                order_direction: Optional direction for ordering ("asc" or "desc").
            
            Returns:
                A list of dictionaries representing the matching rows.
            
            Example:
                read_table_rows(
                    table_name="users",
                    columns="id, name, email",
                    filters={"is_active": True},
                    limit=10,
                    order_by="created_at",
                    order_direction="desc"
                )
            """
            # Get Supabase client
            supabase = client_manager.client
            
            # Start building the query
            query = supabase.table(table_name).select(columns)
            
            # Apply filters if provided
            if filters:
                for column, value in filters.items():
                    query = query.eq(column, value)
            
            # Apply ordering if provided
            if order_by:
                direction = order_direction.lower() if order_direction else "asc"
                if direction not in ["asc", "desc"]:
                    direction = "asc"
                
                if direction == "asc":
                    query = query.order(order_by)
                else:
                    query = query.order(order_by, desc=True)
            
            # Apply limit if provided
            if limit is not None and limit > 0:
                query = query.limit(limit)
            
            # Execute the query
            response = query.execute()
            
            # Return the data
            return response.data
        
    
    def _register_create_tool(self) -> None:
        """
        Register the tool for creating records in Supabase tables.
        """
        @self.mcp.tool()
        def create_table_records(
            table_name: str,
            records: Union[Dict[str, Any], List[Dict[str, Any]]],
            returning: str = "representation"
        ) -> Dict[str, Any]:
            """
            Create one or more records in a Supabase table.
            
            Args:
                table_name: The name of the table to insert records into.
                records: Either a single record as a dictionary or a list of record dictionaries.
                         Each record is a dictionary of column-value pairs.
                returning: What to return after the insert operation. Options are:
                           - "minimal": Return only the primary keys of the inserted records.
                           - "representation": Return the complete inserted records (default).
                           - "headers-only": Return only the response headers, not the records.
            
            Returns:
                A dictionary containing the response data and status.
            
            Example:
                create_table_records(
                    table_name="users",
                    records={"name": "John Doe", "email": "john@example.com"},
                    returning="representation"
                )
                
                # Or for multiple records:
                create_table_records(
                    table_name="users",
                    records=[
                        {"name": "John Doe", "email": "john@example.com"},
                        {"name": "Jane Smith", "email": "jane@example.com"}
                    ]
                )
            """
            # Get Supabase client
            supabase = client_manager.client
            
            # Validate returning parameter
            valid_returning = ["minimal", "representation", "headers-only"]
            if returning not in valid_returning:
                returning = "representation"
            
            try:
                # Execute the insert operation
                response = (
                    supabase.table(table_name)
                    .insert(records)
                    .execute()
                )
                
                # Return the response data
                return {
                    "status": "success",
                    "data": response.data,
                    "count": len(response.data) if response.data else 0
                }
            except Exception as e:
                return {
                    "status": "error",
                    "message": str(e)
                }
    
    def _register_update_tool(self) -> None:
        """
        Register the tool for updating records in Supabase tables.
        """
        @self.mcp.tool()
        def update_table_records(
            table_name: str,
            updates: Dict[str, Any],
            filters: Dict[str, Any],
            returning: str = "representation"
        ) -> Dict[str, Any]:
            """
            Update records in a Supabase table that match the given filters.
            
            Args:
                table_name: The name of the table to update records in.
                updates: A dictionary of column-value pairs to update.
                filters: A dictionary of column-value pairs to filter which records to update.
                returning: What to return after the update operation. Options are:
                           - "minimal": Return only the primary keys of the updated records.
                           - "representation": Return the complete updated records (default).
                           - "headers-only": Return only the response headers, not the records.
            
            Returns:
                A dictionary containing the response data and status.
            
            Example:
                update_table_records(
                    table_name="users",
                    updates={"status": "inactive"},
                    filters={"user_id": 123},
                    returning="representation"
                )
            """
            # Get Supabase client
            supabase = client_manager.client
            
            # Validate returning parameter
            valid_returning = ["minimal", "representation", "headers-only"]
            if returning not in valid_returning:
                returning = "representation"
            
            try:
                # Start building the query
                query = supabase.table(table_name).update(updates)
                
                # Apply filters
                for column, value in filters.items():
                    query = query.eq(column, value)
                
                # Execute the update operation
                response = query.execute()
                
                # Return the response data
                return {
                    "status": "success",
                    "data": response.data,
                    "count": len(response.data) if response.data else 0
                }
            except Exception as e:
                return {
                    "status": "error",
                    "message": str(e)
                }
    
    def _register_delete_tool(self) -> None:
        """
        Register the tool for deleting records from Supabase tables.
        """
        @self.mcp.tool()
        def delete_table_records(
            table_name: str,
            filters: Dict[str, Any],
            returning: str = "representation"
        ) -> Dict[str, Any]:
            """
            Delete records from a Supabase table that match the given filters.
            
            Args:
                table_name: The name of the table to delete records from.
                filters: A dictionary of column-value pairs to filter which records to delete.
                         This is required to prevent accidental deletion of all records.
                returning: What to return after the delete operation. Options are:
                           - "minimal": Return only the primary keys of the deleted records.
                           - "representation": Return the complete deleted records (default).
                           - "headers-only": Return only the response headers, not the records.
            
            Returns:
                A dictionary containing the response data and status.
            
            Example:
                delete_table_records(
                    table_name="users",
                    filters={"user_id": 123},
                    returning="representation"
                )
            """
            # Get Supabase client
            supabase = client_manager.client
            
            # Validate returning parameter
            valid_returning = ["minimal", "representation", "headers-only"]
            if returning not in valid_returning:
                returning = "representation"
            
            # Ensure filters are provided to prevent accidental deletion of all records
            if not filters:
                return {
                    "status": "error",
                    "message": "Filters must be provided to prevent accidental deletion of all records"
                }
            
            try:
                # Start building the query
                query = supabase.table(table_name).delete()
                
                # Apply filters
                for column, value in filters.items():
                    query = query.eq(column, value)
                
                # Execute the delete operation
                response = query.execute()
                
                # Return the response data
                return {
                    "status": "success",
                    "data": response.data,
                    "count": len(response.data) if response.data else 0
                }
            except Exception as e:
                return {
                    "status": "error",
                    "message": str(e)
                }
    
    def run(self) -> None:
        """
        Run the MCP server.
        """
        self.mcp.run(transport="stdio")


def create_server(name: str = "Supabase MCP Server") -> SupabaseMCPServer:
    """
    Create and return a new Supabase MCP server instance.
    
    Args:
        name: Name of the MCP server.
    
    Returns:
        A new SupabaseMCPServer instance.
    """
    return SupabaseMCPServer(name)
if __name__=="__main__":
    server=create_server()
    server.run()