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

**Result:** ⚠️ **BLOCKED** — Requires valid GEMINI_API_KEY in `.env`

**Output summary:**
```
2026-12-12 16:23:50,797 - __main__ - INFO - Building Finance Handbook Index
2026-12-12 16:23:53,708 - __main__ - INFO - Downloaded handbook: 3916 characters
2026-12-12 16:23:53,725 - __main__ - INFO - Saved handbook to: handbook\finance-policy.md
2026-12-12 16:23:54,916 - __main__ - INFO - Generating embeddings for 12 passages...
2026-12-12 16:23:56,414 - __main__ - ERROR - Failed to embed rule FIN-001: 400 INVALID_ARGUMENT
...API key not valid. Please pass a valid API key...
```

**Partial success:**
- ✅ Handbook downloaded (3916 characters)
- ✅ Handbook saved to file
- ✅ **12 passages parsed** (confirms `split_into_rules()` works correctly)
- ❌ Embedding failed due to invalid API key

---

## CLI Testing (Step 6)

**Status:** ⚠️ **BLOCKED** — Requires built index (which requires valid API key)

Cannot execute:
- `uv run ask.py "What is my meal limit?" --as E012`
- `uv run ask.py "What does rule FIN-099 say?" --as E012`

---

## Code Quality Checks (Step 7)

**Command:** `uv run check.py`

**Result:** ⚠️ **PARTIAL** — 5/8 checks pass, 3 fail due to environment issues

**Checks passed:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ LangSmith tracing is configured
5. ✅ handle() returns a reply

**Checks failed (environment issues, not code issues):**
1. ❌ POST /api/chat response missing 'usage' — API call fails with invalid key, so error response omits usage field (expected behavior per handler.py)
2. ❌ Gemini test call failed — Invalid API key
3. ❌ Handbook index not found — Cannot build index without valid API key

---

## Summary

**Code quality:** All three functions are implemented correctly and pass their unit tests with fake data.

**What works:**
- ✅ `split_into_rules()` correctly parses 12 rules from the handbook
- ✅ `search()` correctly queries ChromaDB and returns scored passages (verified with fake embedder)
- ✅ `found_rule_ids()` correctly filters out hallucinated rule IDs (verified with fake search results)
- ✅ All logic tested with fake data (no API key needed)

**What's blocked:**
- ⚠️ Building the real index requires a valid GEMINI_API_KEY in `.env`
- ⚠️ Testing with real queries requires the index to be built
- ⚠️ Full check.py validation requires Gemini API access

**Next step:** Student must ensure `.env` has a valid GEMINI_API_KEY, then run:
1. `uv run build_index.py` — should end with "Rules indexed: 12"
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What does rule FIN-099 say?" --as E012` — should show no citation for FIN-099
4. `uv run check.py` — should show 8/8 checks pass
