""""FastMCP expense-tracking tools with validated, process-local storage."""

import json
import os
import threading
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from fastmcp import FastMCP


mcp = FastMCP("Expense Tracker MCP Server")

# Educational in-memory storage: records reset when this process restarts.
expenses = []
next_expense_id = 1
_expenses_lock = threading.RLock()
_CENT = Decimal("0.01")


def _validated_amount(amount) -> Decimal:
    """Parse a positive finite amount and normalize it to two decimal places."""
    if isinstance(amount, bool):
        raise ValueError("Expense amount must be a finite number greater than zero.")
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Expense amount must be a finite number greater than zero.") from None

    if not value.is_finite() or value <= 0:
        raise ValueError("Expense amount must be a finite number greater than zero.")

    # Bound values before quantizing to avoid pathological Decimal exponents.
    if value > Decimal("999999999999.99"):
        raise ValueError("Expense amount exceeds the supported maximum.")

    try:
        rounded = value.quantize(_CENT, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError("Expense amount cannot be represented to two decimal places.") from None

    if rounded <= 0:
        raise ValueError("Expense amount must be at least 0.01.")
    return rounded


@mcp.tool
def add_expense(amount: float, category: str, description: str) -> str:
    """Record one positive expense with a category and short description."""
    global next_expense_id

    try:
        normalized_amount = _validated_amount(amount)
    except ValueError as error:
        return json.dumps({"error": str(error)})

    if not isinstance(category, str) or not category.strip():
        return json.dumps({"error": "Category cannot be empty."})
    if len(category.strip()) > 80:
        return json.dumps({"error": "Category must be at most 80 characters."})
    if not isinstance(description, str) or not description.strip():
        return json.dumps({"error": "Description cannot be empty."})
    if len(description.strip()) > 500:
        return json.dumps({"error": "Description must be at most 500 characters."})

    with _expenses_lock:
        expense = {
            "id": next_expense_id,
            "amount": float(normalized_amount),
            "category": category.strip().title(),
            "description": description.strip(),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        expenses.append(expense)
        next_expense_id += 1

    return json.dumps(
        {"message": "Expense added successfully.", "expense": expense},
        indent=2,
        allow_nan=False,
    )


@mcp.tool
def get_expenses() -> str:
    """Return all expenses recorded in the current server process."""
    with _expenses_lock:
        snapshot = [dict(expense) for expense in expenses]

    if not snapshot:
        return json.dumps({"message": "No expenses recorded yet.", "expenses": []})

    return json.dumps(
        {"total_records": len(snapshot), "expenses": snapshot},
        indent=2,
        allow_nan=False,
    )


@mcp.tool
def get_total_spending() -> str:
    """Calculate total spending in INR using decimal arithmetic."""
    with _expenses_lock:
        snapshot = [dict(expense) for expense in expenses]

    total = sum((Decimal(str(item["amount"])) for item in snapshot), Decimal("0"))
    total = total.quantize(_CENT, rounding=ROUND_HALF_UP)
    count = len(snapshot)

    return json.dumps(
        {
            "total_spending": float(total),
            "currency": "INR",
            "total_records": count,
        },
        indent=2,
        allow_nan=False,
    )


@mcp.tool
def get_category_summary() -> str:
    """Return category-wise spending totals in INR."""
    with _expenses_lock:
        snapshot = [dict(expense) for expense in expenses]

    category_totals = {}
    for expense in snapshot:
        category = expense["category"]
        category_totals[category] = (
            category_totals.get(category, Decimal("0"))
            + Decimal(str(expense["amount"]))
        )

    summary = {
        category: float(total.quantize(_CENT, rounding=ROUND_HALF_UP))
        for category, total in category_totals.items()
    }

    return json.dumps(
        {"currency": "INR", "category_summary": summary},
        indent=2,
        allow_nan=False,
    )


@mcp.resource("info://server")
def server_info() -> str:
    """Return public information about the MCP server and its storage behavior."""
    info = {
        "name": "Expense Tracker MCP Server",
        "version": "1.0.0",
        "description": (
            "MCP server for recording expenses, calculating spending, "
            "and viewing category summaries."
        ),
        "currency": "INR",
        "storage": "In-memory; data resets when server restarts.",
    }
    return json.dumps(info, indent=2)


def main():
    """Start the MCP server; loopback is the safe local-development default."""
    port = int(os.environ.get("PORT", 8000))
    # Public/network binding must be an explicit deployment configuration.
    host = os.environ.get("HOST", "127.0.0.1")
    mcp.run(
        transport="http",
        host=host,
        port=port,
        stateless_http=True,
    )


if __name__ == "__main__":
    main()
