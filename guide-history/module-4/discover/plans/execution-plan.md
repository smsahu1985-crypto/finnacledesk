# Execution Plan: Module 4 - decide_claim()

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub with the complete implementation of `decide_claim()`. This is the only application code change.

**Why this file:** The function signature and contract are already defined. We're filling in the body.

**Changes:**
- Parse the expense_date string to a date object
- Extract the meal limit for the employee's grade from rules
- Build a set of normalized (vendor, date) pairs from earlier_claims
- Check FIN-001: amount <= meal limit
- Check FIN-003: expense age <= 30 days
- Check FIN-008: not a duplicate
- Determine decision and decided_by based on which checks passed
- Return dictionary with decision, decided_by, and checks list

## Tests to Run

### Unit tests
1. `uv run pytest tests/test_module4.py` - the 11 locked tests for this module
2. `uv run pytest` - all tests including earlier modules

### Integration test
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` - should output "Approved automatically (AUTO-001)"

### Code quality
4. `uv run check.py` - verify no leaked keys, valid imports, formatting

## What We Will Not Do

- **Not changing given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` all stay as-is
- **Not changing locked tests:** `tests/test_module4.py` is locked
- **Not adding extra features:** No logging, no validation beyond what the tests require, no optimization beyond the set-based duplicate lookup
- **Not adding a new test file:** The 11 existing tests are sufficient; we won't write extras unless a gap is found during implementation

## Implementation Order

1. **Parse and extract data** - Convert expense_date string to date, get meal limit for grade
2. **Build duplicate detection set** - Normalize vendors and create set of (vendor, date) tuples from earlier_claims
3. **Check FIN-001** - Compare amount against meal limit, build check dict
4. **Check FIN-003** - Calculate age, compare against 30 days, build check dict
5. **Check FIN-008** - Look up normalized (vendor, date) in set, build check dict
6. **Determine decision** - Based on which checks passed, set decision and decided_by following precedence rules
7. **Return result** - Assemble and return the complete dictionary

## Why This Approach Is Safe

**Pure function:** No side effects - same inputs always produce same outputs. Easy to test, easy to reason about, impossible for external data to influence.

**Duplicate lookup is O(1):** Building the set is O(n) where n is the number of earlier claims, but each check is then O(1). With hundreds of claims per employee, this is fast.

**Dates as dates:** Parsing once prevents string comparison bugs. `date.fromisoformat()` handles YYYY-MM-DD format directly.

**Explicit precedence:** The if/elif chain makes it clear which decision wins when multiple rules fail. Code review can verify the order matches requirements.
