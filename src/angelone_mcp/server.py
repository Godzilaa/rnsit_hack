"""Angel One MCP Server - Main entry point."""

import argparse
import sys
import os
from pathlib import Path

# Add the SmartAPI library to path
_smartapi_path = Path(__file__).parent.parent.parent.parent.parent / "smartapi-python"
if _smartapi_path.exists():
    sys.path.insert(0, str(_smartapi_path))

from mcp.server import FastMCP

from .storage.credentials import CredentialStorage
from .smartapi.auth import AuthManager
from .smartapi.client import SmartAPIClient
from .tools.admin import register_admin_tools
from .tools.orders import register_order_tools
from .tools.portfolio import register_portfolio_tools
from .tools.market import register_market_tools
from .tools.gtt import register_gtt_tools


def create_server(name: str = "angelone-broker") -> FastMCP:
    """Create and configure the Angel One MCP server.

    Args:
        name: Server name for MCP identification

    Returns:
        Configured FastMCP server instance
    """
    # Create MCP server
    mcp = FastMCP(name)

    # Initialize components
    storage = CredentialStorage()
    auth = AuthManager()
    client = SmartAPIClient(auth)

    # Register all tools
    register_admin_tools(mcp, auth, storage)
    register_order_tools(mcp, auth, client, storage)
    register_portfolio_tools(mcp, auth, client, storage)
    register_market_tools(mcp, auth, client, storage)
    register_gtt_tools(mcp, auth, client, storage)

    return mcp


def main():
    """Main entry point for the Angel One MCP server."""
    parser = argparse.ArgumentParser(
        description="Angel One MCP Server - MCP tools for Angel One SmartAPI trading"
    )
    parser.add_argument(
        "--name",
        default="angelone-broker",
        help="Server name for MCP identification"
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Path to configuration file"
    )

    args = parser.parse_args()

    # Create and run server
    server = create_server(name=args.name)
    server.run()


if __name__ == "__main__":
    main()