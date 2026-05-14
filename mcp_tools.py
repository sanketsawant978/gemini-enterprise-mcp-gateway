"""
mcp_tools.py
Contains the business logic and custom tools for the MCP server.
Separating this from the transport layer ensures modular AI development.
"""

from fastmcp import FastMCP

# Initialize the FastMCP server with a clear name for Gemini Enterprise discovery
mcp = FastMCP("Gemini-Enterprise-Server")

@mcp.tool
def get_server_status() -> dict:
    """
    Returns the current operational status, version, and environment of the custom MCP server.
    Use this tool to verify system health before attempting data retrieval.
    """
    return {
        "status": "online", 
        "version": "1.0.0", 
        "environment": "Google Cloud Run"
    }

@mcp.tool
def lookup_customer_record(email: str) -> str:
    """
    Simulates fetching private data from an internal CRM or database.
    Pass a valid customer email address to retrieve their account tier and tenure.
    
    Args:
        email (str): The email address of the customer to look up.
    """
    # TODO: Replace this mock dictionary with a real database connection (e.g., PostgreSQL, Salesforce API)
    mock_db = {
        "admin@example.com": "Customer since 2022. Tier: Enterprise.",
        "test@example.com": "Customer since 2024. Tier: Free."
    }
    
    return mock_db.get(email, "Customer record not found. Please verify the email address.")