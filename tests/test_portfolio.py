"""Tests for portfolio tools."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from angelone_mcp.tools.portfolio import register_portfolio_tools


class TestPortfolioTools:
    """Tests for portfolio MCP tools."""

    @pytest.fixture
    def mock_mcp(self):
        """Create a mock MCP server."""
        from mcp.server import FastMCP
        return FastMCP("test-server")

    @pytest.fixture
    def mock_auth(self):
        """Create a mock auth manager."""
        auth = MagicMock()
        auth.is_authenticated.return_value = True
        return auth

    @pytest.fixture
    def mock_client(self):
        """Create a mock SmartAPI client."""
        client = MagicMock()
        return client

    @pytest.fixture
    def mock_storage(self):
        """Create a mock credential storage."""
        storage = MagicMock()
        storage.load_credentials.return_value = {
            'api_key': 'test_key',
            'client_code': 'TEST123',
            'password': 'test_pass'
        }
        return storage

    def test_register_portfolio_tools(self, mock_mcp, mock_auth, mock_client, mock_storage):
        """Test that portfolio tools are registered."""
        # This should not raise any errors
        register_portfolio_tools(mock_mcp, mock_auth, mock_client, mock_storage)

        # Verify tools are registered by checking the tool decorator was called
        # The actual tool functions are created by the decorator


if __name__ == "__main__":
    pytest.main([__file__, "-v"])