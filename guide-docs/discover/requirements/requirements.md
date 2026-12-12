# Requirements: Module 2 — RAG over the Finance Handbook

## Goal
Enable FinnacleDesk to answer Finance policy questions using the company handbook as the source of truth, not Gemini's training data. The finance team must be able to verify every answer by checking the cited rules, so only rules that the search actually found are shown as sources. Hallucinated rule IDs (like FIN-099) must never appear.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**Requirement:** `split_into_rules(text)` splits the cleaned handbook text into 12 separate rules, one per heading that matches the pattern `### **[RULE_ID] [TITLE]**` (e.g., `### **FIN-001 Meals**`).

**Each rule contains:**
- `rule_id`: the ID extracted from the heading (e.g., "FIN-001")
- `title`: the title extracted from the heading (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading, with whitespace trimmed
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, confirming 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` confirms FIN-001 contains "2,500" but not "FIN-003", proving rules don't swallow each other.

---

### FR2: Find the most relevant handbook rules for a question
**Requirement:** `search(question)` returns the TOP_K (5) most relevant handbook passages, ranked by semantic similarity (cosine similarity of embeddings).

**Each passage contains:**
- All metadata fields: `rule_id`, `title`, `text`, `source`
- `score`: a number from 0.0 to 1.0, calculated as `max(0.0, 1.0 - cosine_distance)`, where higher scores mean better matches

**The passages are sorted best-first** (highest score first).

**Test:** `test_the_closest_rule_comes_first` verifies that with a fake embedder pointing at FIN-003, that rule comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields` confirms descending score order, 0-1 range, and all required fields present.

---

### FR3: Show only verified sources
**Requirement:** `found_rule_ids(reply, passages)` extracts rule IDs from Gemini's reply text and filters them: only IDs that appear in the `passages` list (what the search found) are returned. 

**The order matters:** IDs are returned in the order they first appear in the reply, with no duplicates.

**Rule ID format:** uppercase letters, hyphen, three digits (e.g., FIN-001, AUTO-001, HR-017), matching the pattern `\b[A-Z]+-\d{3}\b`.

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies that when the reply mentions "FIN-099 and FIN-001" but passages only contain FIN-001 and FIN-003, the result is `["FIN-001"]` only. `test_a_made_up_rule_is_never_shown_as_a_source` runs the full handler and confirms FIN-099 (made up) doesn't appear in citations even though the reply mentions it.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find must never be shown as a source to the user.

**How code enforces it:** `found_rule_ids()` uses a whitelist: it starts with the `passages` list (what the search found), extracts all rule IDs from the reply using regex, then returns only the IDs that exist in both lists. If Gemini invents FIN-099, it won't be in `passages`, so it won't be in the returned list.

**Verified by:** Test `test_a_made_up_rule_is_never_shown_as_a_source` explicitly checks this scenario.

---

### G2: Scores must be valid
**What must never happen:** A passage's score must never be negative or greater than 1.0, as this would break the UI's confidence display and citation ranking.

**How code enforces it:** `search()` clamps the score calculation: `max(0.0, 1.0 - distance)`. Even if ChromaDB returns an unexpected distance value, the score stays in the valid 0-1 range.

**Verified by:** Test `test_passages_are_best_first_with_all_their_fields` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

---

### G3: Rules must not swallow each other
**What must never happen:** A rule's text must not include the next rule's heading or content. If FIN-001's text includes FIN-003's content, searches will return the wrong passages.

**How code enforces it:** `split_into_rules()` uses regex to find all headings, then slices text between consecutive headings. Each rule's text ends where the next heading starts (or at the end of the document for the last rule).

**Verified by:** Test `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text contains its own content ("2,500") but not "FIN-003".

---

## Testing Summary

| Test | Verifies |
|------|----------|
| `test_the_handbook_splits_into_its_12_rules` | FR1: 12 rules parsed with valid IDs |
| `test_each_rule_has_its_id_title_and_text` | FR1 & G3: correct title, text boundaries |
| `test_the_closest_rule_comes_first` | FR2: best match has highest score |
| `test_passages_are_best_first_with_all_their_fields` | FR2 & G2: descending order, 0-1 scores, all fields |
| `test_only_rule_ids_the_search_found_are_kept` | FR3: filtering to found IDs only |
| `test_a_made_up_rule_is_never_shown_as_a_source` | FR3 & G1: hallucinated IDs excluded |

All tests run with fake data (no API key needed), except the optional live test which requires a built index and `RUN_LIVE=1`.

---

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped by default)
2. `uv run build_index.py` completes with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` returns a reply citing FIN-001, with only real rule IDs in the citations list
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` returns a reply with no citation for FIN-099 (since it's not a real rule)
5. `uv run check.py` passes all checks
