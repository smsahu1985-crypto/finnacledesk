# Code Generation Plan: Module 4 - decide_claim()

## Implementation Steps

### Step 1: Parse expense_date and prepare data
- [x] Import `date` from `datetime` at the top (already imported)
- [x] Parse `claim["expense_date"]` string to date object using `date.fromisoformat()`
- [x] Extract `claim["grade"]` and `claim["amount"]`
- [x] Extract `claim["vendor"]` for duplicate checking
- [x] Get `rules["meal_limit"]` dictionary and `rules["max_age_days"]`

**Why:** We need dates as date objects for arithmetic, and we'll use these values multiple times so extract them once.

---

### Step 2: Build the duplicate detection set
- [x] Create empty set called `seen_claims`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize vendor: `.strip().upper()` and collapse spaces with `" ".join(vendor.split())`
- [x] Parse earlier claim's `expense_date` to date object
- [x] Add tuple `(normalized_vendor, date)` to the set

**Why:** Building the set once makes each duplicate check O(1). Normalizing vendors here means we can compare directly later.

---

### Step 3: Check FIN-001 (meal limit)
- [x] Look up grade in `rules["meal_limit"]` dictionary
- [x] If grade exists, compare `claim["amount"] <= meal_limit`
- [x] Create check dict with `rule_id: "FIN-001"`, `name: "Meal limit for grade"`, `checked: f"₹{amount} against limit of ₹{limit} for grade {grade}"`, `passed: True/False`
- [x] If grade not in dictionary, set `passed: False` and note in `checked` that no limit exists

**Why:** This is the first rule. Even if it fails, we continue to gather all checks.

---

### Step 4: Check FIN-003 (deadline)
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Compare: `age_days <= rules["max_age_days"]` (which is 30)
- [x] Create check dict with `rule_id: "FIN-003"`, `name: "Claim age deadline"`, `checked: f"{age_days} days old (expense date {expense_date}, deadline {max_age_days} days)"`, `passed: True/False`

**Why:** Date arithmetic gives us the exact number of days. The checked field shows the calculation for audit.

---

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize current vendor: `.strip().upper()` and `" ".join(vendor.split())`
- [x] Create tuple `(normalized_vendor, expense_date)`
- [x] Check if tuple exists in `seen_claims` set
- [x] Create check dict with `rule_id: "FIN-008"`, `name: "Duplicate detection"`, `checked: f"vendor '{vendor}' on {expense_date}"`, `passed: not is_duplicate`

**Why:** Set lookup is O(1) and we've already normalized vendors when building the set.

---

### Step 6: Determine decision and decided_by
- [x] Create list `checks = [check1, check2, check3]`
- [x] Check if FIN-008 failed (duplicate): return `decision: "refused"`, `decided_by: "FIN-008"`
- [x] Else check if FIN-003 failed (deadline): return `decision: "refused"`, `decided_by: "FIN-003"`
- [x] Else check if FIN-001 failed (meal limit): return `decision: "manager_review"`, `decided_by: ""`
- [x] Else all passed: return `decision: "approved"`, `decided_by: "AUTO-001"`

**Why:** This order implements the precedence: duplicate wins over deadline, refusal wins over manager review, only fully passing claims get approved.

---

### Step 7: Return the result dictionary
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

**Why:** This is the contract specified in the docstring.

---

## Checklist Against Requirements

- [ ] Uses set for duplicate detection (O(1) lookup)
- [ ] Normalizes vendors with `.upper()` and space collapsing
- [ ] Compares dates as `datetime.date` objects, not strings
- [ ] All three checks included in returned list
- [ ] Each check has `rule_id`, `name`, `checked`, `passed`
- [ ] Precedence: FIN-008 > FIN-003 > FIN-001, with refusal > manager_review > approved
- [ ] No AI calls, no file I/O, no database access
- [ ] Pure function: deterministic given same inputs
