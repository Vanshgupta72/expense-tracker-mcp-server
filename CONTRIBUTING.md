# Contributing

Contributions that improve correctness, usability, test coverage, and MCP interoperability are welcome.

## Development checks

1. Use Python 3.11 or newer.
2. Install the project: `python -m pip install -e . pytest`.
3. Run tests: `python -m pytest -q`.

## Pull requests

- Keep changes focused and explain the problem being solved.
- Add tests for new tools, validation rules, and error paths.
- Preserve decimal-safe monetary calculations.
- Do not commit local databases, credentials, or environment files.
- Update the README when tool schemas or client setup change.

The current implementation uses in-memory storage; do not imply durable multi-user persistence unless that capability is implemented and tested.
