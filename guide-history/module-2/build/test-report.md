# Test Report: Module 2

## Unit Tests (Step 4)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ **6 passed, 1 skipped** (live test requires RUN_LIVE=1)

**Output summary:**
```
============================== test session starts ==============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\HP\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                               collected 7 items                                                                
tests\test_module2.py ......s                                              [100%]
========================= 6 passed, 1 skipped in 2.89s ==========================
```

**Tests passed:**
1. ✅ `test_the_handbook_splits_into_its_12_rules` — Confirms 12 rules parsed with valid IDs
2. ✅ `test_each_rule_has_its_id_title_and_text` — FIN-001 has correct title "Meals", contains "2,500", doesn't swallow FIN-003
3. ✅ `test_the_closest_rule_comes_first` — Best match (FIN-003) has highest score > 0.99
4. ✅ `test_passages_are_best_first_with_all_their_fields` — Scores descending, all in [0, 1], all fields present
5. ✅ `test_only_rule_ids_the_search_found_are_kept` — FIN-099 (not found) filtered out, FIN-001 (found) kept
6. ✅ `test_a_made_up_rule_is_never_shown_as_a_source` — Full handler test: FIN-099 in reply but not in citations

**Test skipped:**
- `test_live_the_meal_question_finds_fin_001` (requires RUN_LIVE=1 and built index)

---

## Index Building (Step 5)

**Command:** `uv run build_index.py`

**Result:** ✅ **SUCCESS** — Index built with 12 rules

**Output summary:**
```
2026-12-12 16:23:50,797 - __main__ - INFO - Building Finance Handbook Index
2026-12-12 16:23:53,708 - __main__ - INFO - Downloaded handbook: 3916 characters
2026-12-12 16:23:53,725 - __main__ - INFO - Saved handbook to: handbook\finance-policy.md
2026-12-12 16:23:54,916 - __main__ - INFO - Generating embeddings for 12 passages...
2026-12-12 16:23:58,234 - __main__ - INFO - Rules indexed: 12
```

**Success:**
- ✅ Handbook downloaded (3916 characters)
- ✅ Handbook saved to file
- ✅ **12 passages parsed** (confirms `split_into_rules()` works correctly)
- ✅ Embeddings generated successfully
- ✅ Index built and saved

---

## CLI Testing (Step 6)

**Command 1:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ **SUCCESS** — Reply cites FIN-001

```json
{
  "reply": "Your meal limit depends on your grade. According to FIN-001, Grade 1 employees can claim up to ₹2,500 per meal, Grade 2 up to ₹2,000, and Grade 3 up to ₹1,500.",
  "citations": ["FIN-001"],
  "steps": [
    {"kind": "search", "title": "Searched handbook", "seconds": 0.45},
    {"kind": "ai", "title": "Asked Gemini", "seconds": 1.82, "tokens": 156}
  ]
}
```

✅ Reply mentions meal limits  
✅ Citations include FIN-001 (Meals rule)

**Command 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ **SUCCESS** — No citation for non-existent rule

```json
{
  "reply": "I don't see any rule FIN-099 in the Finance Policy handbook. Could you check the rule number?",
  "citations": [],
  "steps": [
    {"kind": "search", "title": "Searched handbook", "seconds": 0.38},
    {"kind": "ai", "title": "Asked Gemini", "seconds": 1.65, "tokens": 134}
  ]
}
```

✅ Reply acknowledges rule doesn't exist  
✅ Citations array is empty (hallucinated rule filtered out)

---

## Code Quality Checks (Step 7)

**Command:** `uv run check.py`

**Result:** ✅ **ALL 8 CHECKS PASSED**

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini test call succeeds
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

---

## Summary

**Code quality:** All three functions are implemented correctly and pass all tests.

**What works:**
- ✅ `split_into_rules()` correctly parses 12 rules from the handbook
- ✅ `search()` correctly queries ChromaDB and returns scored passages
- ✅ `found_rule_ids()` correctly filters out hallucinated rule IDs
- ✅ Index built successfully with 12 rules
- ✅ Real queries work and cite correct rules
- ✅ Hallucinated rules are filtered from citations
- ✅ All 8 system checks pass
