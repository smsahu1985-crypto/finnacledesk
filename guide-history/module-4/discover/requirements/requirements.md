# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three finance rules, in pure Python with no AI, file access, or database calls. The function must be deterministic and testable: given the same inputs, it always returns the same decision.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by employee grade
Check the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim at or under the limit passes this check. A claim over the limit, or when no limit exists for that grade, cannot be auto-approved and goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Apply FIN-003 deadline (30 days)
Calculate the age of the expense by subtracting the expense date from today. A claim that is at most 30 days old passes. A claim 31 days old or older is refused with `decided_by: "FIN-003"`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 duplicate detection
Build a set of (vendor, date) tuples from earlier_claims at the start, normalizing vendor names to uppercase and collapsing spaces (so "Cafe  Aroma" becomes "CAFE AROMA"). Check if the current claim's normalized (vendor, date) pair exists in this set. If found, refuse with `decided_by: "FIN-008"`.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision with full audit trail
Return a dictionary with `decision` (approved/refused/manager_review), `decided_by` (rule ID or empty string), and `checks` (list of all three rule checks). Each check records `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

### FR5: Process rules in order with correct precedence
Check rules in order: FIN-001, FIN-003, FIN-008. A claim passing all three is approved with `decided_by: "AUTO-001"`. Refusal from FIN-003 or FIN-008 wins over manager_review from FIN-001. A duplicate (FIN-008) takes precedence over a late claim (FIN-003) when both apply.

**Test:** `test_a_duplicate_wins_over_the_deadline`

## Guardrails: What Must Never Happen

### G1: No AI calls or external dependencies
The decision logic must be pure Python. No calls to Gemini, no file reads, no database queries, no system clock access. Everything needed arrives as function arguments. **Enforcement:** The function signature accepts only four arguments; using anything else would require imports that code review catches.

### G2: Never auto-approve unclear cases
Anything not explicitly passing all three rules goes to "manager_review" or "refused", never "approved". Examples: amount over limit, unknown grade, no limit for grade. **Enforcement:** The approval path requires explicit checks that all three rules passed; any missing or failed check triggers the else branch to manager_review.

### G3: Dates must be compared as dates, not strings
Parsing string dates to `datetime.date` objects prevents errors like "2026-11-9" (single digit) vs "2026-11-09" being treated as different. **Enforcement:** Use `datetime.strptime()` or `date.fromisoformat()` to parse dates before any comparison.

### G4: Vendor matching must be case-insensitive and space-insensitive
"Cafe Aroma", "CAFE AROMA", and "cafe  aroma" must all match. **Enforcement:** Normalize with `.upper()` and `" ".join(vendor.split())` before building the duplicate set and before checking.

## How Requirements Are Tested

- **Unit tests:** `tests/test_module4.py` has 11 tests covering all three rules, edge cases (exactly at limit, 30 vs 31 days), precedence, and return structure.
- **Integration test:** File RC-14.png as employee E012 through `ask.py`, confirm it's approved automatically (AUTO-001).
- **Full suite:** `uv run pytest` ensures earlier modules still work.
- **Code quality:** `uv run check.py` verifies no keys leaked, all imports valid, code formatted.
