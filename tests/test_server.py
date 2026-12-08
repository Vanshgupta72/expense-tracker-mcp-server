import json

from main import (
    add_expense,
    expenses,
    get_category_summary,
    get_expenses,
    get_total_spending,
    mcp,
    server_info,
)
import main


def setup_function():
    expenses.clear()
    main.next_expense_id = 1


def test_server_has_expected_name():
    assert mcp.name == "Expense Tracker MCP Server"


def test_add_expense_normalizes_and_assigns_id():
    result = json.loads(add_expense(10.235, " food ", " lunch "))
    assert result["expense"]["id"] == 1
    assert result["expense"]["amount"] == 10.24
    assert result["expense"]["category"] == "Food"
    assert result["expense"]["description"] == "lunch"


def test_invalid_non_finite_or_non_positive_amounts_are_rejected():
    for amount in (0, -1, float("nan"), float("inf"), -float("inf"), True, 0.001, 1e100):
        result = json.loads(add_expense(amount, "Food", "Lunch"))
        assert "error" in result

    assert expenses == []


def test_blank_category_and_description_are_rejected():
    assert "error" in json.loads(add_expense(10, " ", "Lunch"))
    assert "error" in json.loads(add_expense(10, "Food", " "))
    assert expenses == []


def test_total_and_category_summary_use_decimal_totals():
    add_expense(0.10, "Food", "Snack")
    add_expense(0.20, "Food", "Lunch")
    add_expense(1.25, "Travel", "Bus")

    total = json.loads(get_total_spending())
    summary = json.loads(get_category_summary())

    assert total["total_spending"] == 1.55
    assert total["currency"] == "INR"
    assert summary["category_summary"] == {"Food": 0.30, "Travel": 1.25}


def test_expense_list_returns_snapshot_and_server_info():
    add_expense(50, "Books", "Notebook")

    result = json.loads(get_expenses())
    info = json.loads(server_info())

    assert result["total_records"] == 1
    assert result["expenses"][0]["description"] == "Notebook"
    assert info["storage"].startswith("In-memory")



def test_category_and_description_lengths_are_bounded():
    assert "error" in json.loads(add_expense(10, "x" * 81, "Lunch"))
    assert "error" in json.loads(add_expense(10, "Food", "x" * 501))
    assert expenses == []


def test_amount_above_supported_maximum_is_rejected():
    result = json.loads(add_expense(1_000_000_000_000, "Food", "Lunch"))
    assert "error" in result
    assert expenses == []
