# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is an MCP server built with FastMCP. Adding a tool means decorating a function with `@mcp.tool()`. The server discovers it automatically.

**How:**
1. Create a Pydantic input model with no fields (enforces no arguments)
2. Write the tool function with the `@mcp.tool()` decorator
3. Write a clear docstring describing what the tool returns (for the AI model)
4. Read the asker_id from `ctx.request_context.meta` using `asker_id_from(ctx)`
5. If no asker, raise an error
6. Load `data/expense_claims.csv` using Python's csv module
7. Filter claims where employee_id matches asker_id
8. Sort by submitted_on descending
9. Return as JSON (list of dicts)

---

## Tests to Write

No new test files are needed. All requirements are covered by the existing `tests/test_module3a.py`:
- Tool registration: `test_the_tool_exists`
- Security (only own claims): `test_an_employee_sees_only_their_own_claims`
- Sorting: `test_claims_come_newest_first`
- Field presence: `test_each_claim_has_the_described_fields`
- No inputs: `test_the_tool_takes_no_inputs`
- Missing asker: `test_a_call_with_no_asker_is_refused`
- Empty result: `test_an_unknown_employee_gets_no_claims`

---

## What Will Not Be Done

**No changes to:**
- `mcp_runtime.py` — already passes asker_id in meta
- `handler.py` — Module 3b will integrate the tool into the chat flow
- `tests/test_module3a.py` — locked, do not modify
- CSV files in `data/` — given data

**No new features:**
- No claim filtering by status or date range
- No claim validation or error checking beyond missing asker
- No caching of CSV data (load fresh each call)
- No authentication beyond checking asker_id exists
- No logging of which claims were accessed (beyond the standard logger.info call)

**No library changes:**
- Use `mcp` 1.30.0 as pinned in `pyproject.toml`
- Use Python standard library for CSV reading (`csv` module)

---

## Order of Work

1. **Create the Pydantic input model** — empty class (no fields)
2. **Write the tool function skeleton** — decorator, docstring, parameter with Context
3. **Add security check** — read and validate asker_id
4. **Load and parse CSV** — read data/expense_claims.csv into dicts
5. **Filter and sort** — keep only asker's claims, sort by submitted_on descending
6. **Return JSON** — convert list to JSON string
7. **Run tests** — `uv run pytest tests/test_module3a.py`
8. **Test with tools_check.py** — verify E017 and E012 results
9. **Run checks** — `uv run check.py`

Each step builds on the previous: we need the input model before the function signature, security check before data access, filtering before sorting, and all functionality before testing.
