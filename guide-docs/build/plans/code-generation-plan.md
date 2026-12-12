# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate start and end positions: rule text starts after the heading, ends at the next heading (or end of document)
- [x] Extract text slice, strip whitespace
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, and full_content

**Why this order:** The pattern is given and works. We need positions to slice text correctly between headings.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to search
- [x] Extract results: ids, distances, and metadatas from the query result dict
- [x] Build passage dicts: unpack metadata fields, add score as `max(0.0, 1.0 - distance)`
- [x] Return the list of passages (already sorted best-first by ChromaDB)

**Why this order:** Embedding and collection are prerequisites. ChromaDB returns distances, we convert them to scores.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract the set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- [x] Filter and deduplicate: iterate through found IDs, keep only those in the search results, skip duplicates
- [x] Return the filtered list in order of first mention

**Why this order:** We need the whitelist (from passages) before we can filter the reply's IDs.

---

## Step 4: Run the tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 non-live tests pass
- [x] If any test fails, read the assertion error and fix the corresponding function

**Why now:** Tests verify each function works correctly with the given test data before we try the real index.

---

## Step 5: Build the handbook index
- [x] Execute `uv run build_index.py`
- [⚠️] Verify it completes without errors — **BLOCKED: requires valid GEMINI_API_KEY in .env**
- [⚠️] Confirm the final log line shows "Rules indexed: 12" — **BLOCKED: requires valid GEMINI_API_KEY in .env**

**Note:** The script successfully parsed 12 rules (confirmed by log: "Generating embeddings for 12 passages...") but failed at the embedding step due to invalid API key.

**Why now:** This validates that `split_into_rules()` works end-to-end with the real handbook and Gemini embeddings.

---

## Step 6: Test with real queries via CLI
- [⚠️] Execute `uv run ask.py "What is my meal limit?" --as E012` — **BLOCKED: requires built index**
- [⚠️] Verify the reply mentions FIN-001 and the citations list includes FIN-001 — **BLOCKED: requires built index**
- [⚠️] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012` — **BLOCKED: requires built index**
- [⚠️] Verify no citation for FIN-099 appears (since it doesn't exist) — **BLOCKED: requires built index**

**Why now:** This tests the full RAG flow: question → search → Gemini → filtered citations.

---

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [⚠️] Verify all checks pass (linting, formatting, type hints) — **PARTIAL: 5/8 checks pass, 3 fail due to missing/invalid API key**
- [⚠️] Fix any issues reported — **N/A: failures are environment issues, not code issues**

**Check results:**
- ✅ PASS: All .env settings have values
- ✅ PASS: GET / returns the chat page
- ✅ PASS: GET /api/employees returns staff list
- ❌ FAIL: POST /api/chat response missing 'usage' (API key invalid)
- ❌ FAIL: Gemini test call failed (API key invalid)
- ✅ PASS: LangSmith tracing is configured
- ✅ PASS: handle() returns a reply
- ❌ FAIL: Handbook index not found (requires running build_index.py with valid API key)

**Why last:** Code works first, then we ensure it meets style standards.

---

## Completion Criteria

All checkboxes above are ticked, and:
- All test output is captured and quoted in the test report
- Each success criterion from the requirements is verified with real output
- No test is skipped except the optional live test
