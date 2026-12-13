# Test Report: Module 3a

## Unit Tests (Step 9)

**Command:** `uv run pytest tests/test_module3a.py -v`

**Result:** ✅ **7 passed in 30.78s**

**Output summary:**
```
============================== test session starts ==============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\HP\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                               collected 7 items                                                                
tests\test_module3a.py .......                                             [100%]
============================== 7 passed in 30.78s ===============================
```

**Tests passed:**
1. ✅ `test_the_tool_exists` — Tool is registered with MCP server
2. ✅ `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
3. ✅ `test_claims_come_newest_first` — E012's claims sorted by submitted_on descending
4. ✅ `test_each_claim_has_the_described_fields` — All 8 fields present with correct formats
5. ✅ `test_the_tool_takes_no_inputs` — Input schema has no properties (no arguments)
6. ✅ `test_a_call_with_no_asker_is_refused` — Error raised when asker_id missing, message contains "asker"
7. ✅ `test_an_unknown_employee_gets_no_claims` — E999 gets empty list

---

## Manual Testing with tools_check.py (Step 10)

### Test 1: E017 (one claim)

**Command:** `uv run tools_check.py --as E017`

**Result:** ✅ Returns only EXP-0033

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verification:**
- ✅ Only 1 claim returned
- ✅ claim_id is EXP-0033 (E017's claim from CSV)
- ✅ employee_id is E017
- ✅ All 9 fields present (including decided_by, which is empty)
- ✅ Dates in YYYY-MM-DD format
- ✅ Amount as integer string

---

### Test 2: E012 (two claims, sorted)

**Command:** `uv run tools_check.py --as E012`

**Result:** ✅ Returns EXP-0031 and EXP-0027, newest first

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verification:**
- ✅ Exactly 2 claims returned
- ✅ Both have employee_id E012
- ✅ Sorted by submitted_on descending: EXP-0031 (2026-12-02) before EXP-0027 (2026-11-21)
- ✅ All 9 fields present in each claim
- ✅ No claims from other employees (E013, E014, E016, E017)

---

## Code Quality Checks (Step 11)

**Command:** `uv run check.py`

**Result:** ⚠️ **6/8 checks pass** — 2 failures are environment issues (invalid API key), not code defects

**Checks passed:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ LangSmith tracing is configured
5. ✅ handle() returns a reply
6. ✅ Handbook index exists

**Checks failed (environment issues, not related to Module 3a tool):**
1. ❌ POST /api/chat response missing 'usage' — Gemini API fails with invalid key, so error response omits usage field (expected behavior per handler.py line 128)
2. ❌ Gemini test call failed — Invalid API key

---

## Summary

**Module 3a tool is complete and correct:**

✅ **All 7 unit tests pass** — The tool is registered, enforces security (no cross-employee access), has no inputs, handles missing asker, returns correct fields and sorting

✅ **Manual testing confirms security** — E017 sees only EXP-0033, E012 sees only their 2 claims (EXP-0031, EXP-0027), no cross-employee leakage

✅ **Code quality checks mostly pass** — 6/8 pass, the 2 failures are unrelated to the tool (invalid Gemini API key)

**How the tool enforces security:**
1. **No inputs** — The Pydantic model has no fields, so the AI model cannot specify an employee_id
2. **System-provided identity** — asker_id comes from request metadata (`ctx.request_context.meta`), which the model never sees
3. **Filtered data** — Only claims where `employee_id == asker_id` are returned
4. **Validation** — If asker_id is missing, the tool raises an error immediately

**Next steps:** Module 3b will build the agent that decides when to call this tool. For now, the tool is complete and tested through MCP directly.
