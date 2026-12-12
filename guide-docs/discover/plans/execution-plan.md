# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` (modify)
**What:** Fill in the `split_into_rules(text)` function.

**Why:** The handbook needs to be parsed into individual rule passages before they can be embedded and stored in ChromaDB. Currently the function raises `NotImplementedError`.

**How:** Use the given `RULE_ID_PATTERN` regex to find all headings (e.g., `### **FIN-001 Meals**`). For each match, extract the rule_id (group 1) and title (group 2). Slice the text between consecutive headings to get each rule's content. Return a list of dicts with rule_id, title, text (trimmed), and full_content.

---

### 2. `handbook_search.py` (modify)
**What:** Fill in two functions: `search(question)` and `found_rule_ids(reply, passages)`.

**Why:** These are the core RAG operations — searching the handbook and filtering citations to prevent hallucinations.

**How:**
- `search()`: Call `embed_question()` to get the query vector, call `open_collection()` to get the ChromaDB collection, use `collection.query()` with the vector and TOP_K=5. Convert the results to a list of dicts with metadata fields plus score (clamped to 0-1), sorted descending by score.
- `found_rule_ids()`: Use the `RULE_ID` regex to find all IDs in the reply text. Filter to keep only IDs that appear in `passages[i]["rule_id"]`. Return them in first-mention order with no duplicates.

---

## Tests to Write

No new test files are needed. All requirements are covered by the existing `tests/test_module2.py`:
- Splitting: `test_the_handbook_splits_into_its_12_rules`, `test_each_rule_has_its_id_title_and_text`
- Searching: `test_the_closest_rule_comes_first`, `test_passages_are_best_first_with_all_their_fields`
- Filtering: `test_only_rule_ids_the_search_found_are_kept`, `test_a_made_up_rule_is_never_shown_as_a_source`

The live test (`test_live_the_meal_question_finds_fin_001`) is optional and runs only with `RUN_LIVE=1`.

---

## What Will Not Be Done

**No changes to:**
- `handler.py` — already calls `search()` and `found_rule_ids()` correctly
- `main.py` or `ui/` — the web interface is out of scope
- `build_index.py` download, cleaning, embedding, or storage logic — these are given and work
- `handbook_search.py` helpers `open_collection()` and `embed_question()` — these are given
- `tests/test_module2.py` — locked, do not modify

**No new features:**
- No caching of search results
- No pagination of search results
- No fuzzy matching or spelling correction
- No ranking adjustments beyond cosine similarity
- No multi-language support

**No library changes:**
- Keep `chromadb==1.5.9` as pinned in `pyproject.toml`
- Use only the given imports and patterns

---

## Order of Work

1. **Fill `split_into_rules()`** — parse the handbook into rules
2. **Fill `search()`** — query ChromaDB and return scored passages
3. **Fill `found_rule_ids()`** — filter citations to prevent hallucinations
4. **Run tests** — `uv run pytest tests/test_module2.py`
5. **Build the index** — `uv run build_index.py` to verify the split function works end-to-end
6. **Test through CLI** — `uv run ask.py` with the two success criteria questions
7. **Run checks** — `uv run check.py` for linting and formatting

Each step builds on the previous one: rules must be parsed before they can be embedded, embeddings must be stored before they can be searched, and search results must exist before citations can be filtered.
