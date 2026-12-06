from main import mcp


def test_server_has_expected_name():
    assert mcp.name == "Expense Tracker MCP Server"
