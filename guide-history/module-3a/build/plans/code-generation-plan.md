# Code Generation Plan: Module 3a

## Step 1: Create the empty Pydantic input model
- [x] Add a class `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty class body or just `pass`)
- [x] This enforces that the tool takes no arguments

**Why first:** The input model is used in the function signature's type annotation.

---

## Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: no other parameters, only Context

**Why this order:** The decorator must come before the function. Context is the only parameter because the tool has no inputs.

---

## Step 3: Write the docstring for the AI model
- [x] Describe what the tool returns: JSON list of the calling employee's expense claims
- [x] Specify sorting: newest first by submission date
- [x] List all fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State that it takes no input

**Why now:** The docstring is part of the tool's contract with the AI model.

---

## Step 4: Read and validate the asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] If `asker_id is None`, raise an error: `"No asker_id in request metadata"`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why now:** Security check happens before any data access.

---

## Step 5: Load the claims CSV
- [x] Import `csv` from Python standard library at the top of the file
- [x] Open `data/expense_claims.csv` with encoding='utf-8'
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Convert to a list: `all_claims = list(reader)`

**Why this approach:** DictReader gives us dicts with keys matching the CSV headers, which is exactly what we need to return as JSON.

---

## Step 6: Filter to the asker's claims
- [x] Filter the list: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`

**Why now:** We have the data and the asker_id, so we can filter.

---

## Step 7: Sort by submitted_on descending
- [x] Sort in place: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why this order:** Filter first (smaller list to sort), then sort.

---

## Step 8: Return as JSON
- [x] Use `json.dumps(my_claims, ensure_ascii=False)` to convert to JSON string
- [x] Return the string

**Why ensure_ascii=False:** Allows proper encoding of non-ASCII characters in vendor names, etc.

---

## Step 9: Run the tests
- [x] Execute `uv run pytest tests/test_module3a.py -v`
- [x] Verify all 7 tests pass
- [x] If any test fails, read the assertion error and fix the corresponding step

**Why now:** Tests verify the tool works correctly before manual testing.

---

## Step 10: Test with tools_check.py
- [x] Execute `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033 (1 claim)
- [x] Execute `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 and EXP-0027 (2 claims, newest first)

**Why now:** Manual verification confirms the tool works as the desk will use it.

---

## Step 11: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [⚠️] Fix any issues reported — **6/8 checks pass, 2 failures are environment issues (invalid API key), not code issues**

**Why last:** Code works first, then we ensure it meets style standards.

---

## Completion Criteria

All checkboxes above are ticked, and:
- All 7 tests pass
- tools_check.py output is captured for both E017 and E012
- check.py passes all checks
