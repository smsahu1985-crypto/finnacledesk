# Requirements: Module 3a — Expense Claims Tool

## Goal
Add an MCP tool that lets employees retrieve their own expense claims. The tool is security-critical: an employee must never see another employee's claims, regardless of how the AI model phrases its question. The tool enforces this by reading who is asking from the system (the request's metadata), not from the model's arguments.

This is part 3a of the agent toolkit. Part 3b (later) will build the agent that decides when to call this tool. For now, the tool is tested directly through MCP, not through the chat page.

## Functional Requirements

### FR1: Return only the asker's claims
**Requirement:** The tool `get_my_expense_claims` reads the `asker_id` from the request metadata (using `getattr(ctx.request_context.meta, "asker_id", None)`), loads all claims from `data/expense_claims.csv`, filters to claims where `employee_id` matches `asker_id`, and returns them as a JSON list.

**Each claim contains all 9 CSV fields:** claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

**Dates are strings in YYYY-MM-DD format.** Amounts are integers representing rupees.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that employee E017 sees only claim EXP-0033 (and no other employee's claims). `test_an_unknown_employee_gets_no_claims` confirms that an employee with no claims gets an empty list `[]`.

---

### FR2: Claims are sorted newest first
**Requirement:** Claims are sorted by `submitted_on` date, descending (newest submission first). This is when the employee filed the claim, not when the expense occurred.

**Test:** `test_claims_come_newest_first` checks that E012's claims are returned as ["EXP-0031", "EXP-0027"], where EXP-0031 was submitted on 2026-12-02 and EXP-0027 on 2026-11-21.

---

### FR3: The tool has no inputs
**Requirement:** The tool accepts no arguments. Its Pydantic input model has no fields, so the AI model has no way to specify an employee ID. This prevents the model from requesting another employee's claims, even if confused or prompted maliciously.

**The asker is determined by the system,** not by the model. `mcp_runtime.py` passes `asker_id` in the request's `_meta`, which the tool reads with `asker_id_from(ctx)`.

**Test:** `test_the_tool_takes_no_inputs` loads the tool's JSON schema and asserts that `inputSchema["properties"]` is empty.

---

### FR4: Clear description for the AI model
**Requirement:** The tool's docstring describes what it returns and in what format, written for the AI model to understand:
- Returns a JSON list of the calling employee's expense claims
- Sorted newest first (by submission date)
- Each claim has: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- Takes no input

**Test:** Manual review of the docstring ensures it's clear and complete. The model will use this description to decide when to call the tool and how to interpret its output.

---

## Guardrails

### G1: No access to others' claims
**What must never happen:** An employee must never retrieve another employee's claims, regardless of how the AI model constructs the request.

**How code enforces it:**
1. The tool accepts no arguments (Pydantic model with no fields), so the model cannot specify an employee_id.
2. The tool reads `asker_id` from `ctx.request_context.meta`, which the model never sees or controls. Only the desk (mcp_runtime.py) sets this value.
3. The CSV is filtered to `employee_id == asker_id` before returning results.

**Verified by:** `test_an_employee_sees_only_their_own_claims` confirms E017 sees only EXP-0033 (their claim), not claims from E012, E013, etc.

---

### G2: Calls without an asker are refused
**What must never happen:** A tool call with no `asker_id` in the metadata must not succeed. If the desk or test fails to provide the asker, the tool must raise a clear error rather than returning all claims or empty results.

**How code enforces it:** At the start of the tool function, check `asker_id = asker_id_from(ctx)`. If `asker_id is None`, raise an error: "No asker_id in request metadata".

**Verified by:** `test_a_call_with_no_asker_is_refused` calls the tool without passing `meta`, confirms the result is an error, and checks that the error message contains "asker".

---

### G3: No logging to stdout
**What must never happen:** The tool must not write to standard output (print, sys.stdout). The MCP server uses stdout for the JSON-RPC protocol; a single print statement breaks the connection.

**How code enforces it:** Use `logger.info()` or `logger.error()` for all logging, which writes to stderr by default. Never call `print()` in server.py.

**Verified by:** Manual review of the code and successful test runs (if stdout were corrupted, all tests would fail with connection errors).

---

## Testing Summary

| Test | Verifies |
|------|----------|
| `test_the_tool_exists` | The tool is registered with the MCP server |
| `test_an_employee_sees_only_their_own_claims` | FR1 & G1: only the asker's claims are returned |
| `test_claims_come_newest_first` | FR2: sorted by submitted_on descending |
| `test_each_claim_has_the_described_fields` | FR1 & FR4: all 8 required fields present, correct format |
| `test_the_tool_takes_no_inputs` | FR3 & G1: no arguments, model can't specify employee |
| `test_a_call_with_no_asker_is_refused` | G2: missing asker_id raises an error |
| `test_an_unknown_employee_gets_no_claims` | FR1: empty list for employees with no claims |

All tests use the real MCP server and CSV data; no API key is needed.

---

## Success Criteria

1. All tests in `tests/test_module3a.py` pass
2. `uv run tools_check.py --as E017` returns only EXP-0033 (E017's claim)
3. `uv run tools_check.py --as E012` returns only E012's two claims (EXP-0031, EXP-0027)
4. `uv run check.py` passes all checks
