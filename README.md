# Expense Tracker MCP Server

[![CI](https://github.com/Vanshgupta72/expense-tracker-mcp-server/actions/workflows/python-ci.yml/badge.svg)](https://github.com/Vanshgupta72/expense-tracker-mcp-server/actions/workflows/python-ci.yml)

A lightweight **Model Context Protocol (MCP)** server that exposes expense-tracking tools to compatible MCP clients.

The current version demonstrates how an AI assistant can call structured tools to record expenses, retrieve entries, calculate total spending, and summarize spending by category.

> **Current status:** Educational prototype. Expense records are stored in an in-memory Python list and are lost whenever the server process restarts. This version is not a persistent personal-finance database.

## MCP tools

| Tool | Inputs | Purpose |
|---|---|---|
| `add_expense` | `amount`, `category`, `description` | Validate and record one expense |
| `get_expenses` | None | Return all expenses recorded in the current process |
| `get_total_spending` | None | Calculate the total in INR |
| `get_category_summary` | None | Group recorded spending by category |

The server also exposes an informational resource:

- `info://server` — server name, version, description, currency, and storage behavior.

## How it works

```mermaid
flowchart TD
    A[AI assistant / MCP client] --> B[HTTP MCP endpoint]
    B --> C[FastMCP server]
    C --> D[Tool argument validation]
    D --> E[In-memory expense list]
    E --> F[Expense records]
    E --> G[Total spending]
    E --> H[Category summary]
    F --> C
    G --> C
    H --> C
    C --> B
    B --> A
```

### Expense record format

Each accepted record contains:

- A sequential ID.
- Amount rounded to two decimal places.
- Title-cased category.
- Description.
- UTC creation timestamp.

Amounts must be finite and positive, are rounded to two decimal places using decimal arithmetic, and cannot exceed INR 999,999,999,999.99. Categories are limited to 80 characters and descriptions to 500 characters; both must be non-blank.

## Technology stack

- Python 3.11+
- FastMCP 4.x
- HTTP transport for remote MCP clients
- Python in-memory data structures and JSON serialization

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/Vanshgupta72/expense-tracker-mcp-server.git
cd expense-tracker-mcp-server
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the project

```bash
python -m pip install --upgrade pip
pip install -e .
```

### 4. Start the MCP server

```bash
expense-tracker-mcp-server
```

Alternatively:

```bash
python main.py
```

The local server listens on port `8000` by default and exposes the MCP HTTP endpoint at:

```text
http://127.0.0.1:8000/mcp
```

The server reads the `PORT` environment variable when deployed on a hosting platform.

### 5. Run the example MCP client

Keep the server running. Open another terminal, activate the same virtual environment, and run:

```bash
python src/test_client.py
```

The example client connects to the local endpoint, lists available tools, adds two sample expenses, and requests the total, category summary, and expense list.

## Example tool call

```json
{
  "amount": 250,
  "category": "Food",
  "description": "Lunch"
}
```

A successful call returns the created expense and its generated ID.

## Repository structure

```text
expense-tracker-mcp-server/
├── main.py                 # FastMCP server and expense tools
├── src/
│   └── test_client.py      # Example MCP client
├── tests/
│   └── test_server.py      # Import and server registration smoke test
├── .github/
│   └── workflows/
│       └── python-ci.yml   # Automated CI checks
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Limitations and next improvements

- **No persistence:** data is held in memory and resets after a restart.
- **No authentication or authorization:** do not expose the endpoint publicly with real personal-finance data.
- **No user separation:** all connected clients in the same process share the same expense list.
- **No editing or deletion:** the current tools only add, read, and summarize.
- **No currency conversion:** amounts are reported as INR; the server does not infer or convert other currencies.
- **No production security review:** deployment behind authentication, transport protection, rate limits, and persistent storage would be required before handling real financial records.

Potential next steps include SQLite/PostgreSQL persistence, per-user data isolation, update/delete tools, date-range filters, and authenticated deployment.

## Maintainer

[Vansh Gupta](https://github.com/Vanshgupta72)
