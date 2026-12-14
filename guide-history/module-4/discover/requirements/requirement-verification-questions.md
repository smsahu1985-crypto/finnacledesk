# Requirement Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare vendors by normalizing only spaces and capitals, or should we also handle other variations like punctuation?

**Options:**
- A. Normalize only spaces (collapse multiple spaces to one, trim ends) and capitals (case-insensitive)
- B. Also remove punctuation (e.g., "Cafe-Aroma" matches "Cafe Aroma")
- C. Keep punctuation but normalize spaces and capitals
- D. Other (please describe)

[Answer]: A
**Why:** The docstring specifies "ignoring capitals and extra spaces" with the example "Cafe  Aroma" matching "CAFE AROMA". This tells us exactly what to normalize: capitals and spaces, nothing more.


---

## Question 2: Return structure for checks
Each check needs `rule_id`, `name`, `checked`, and `passed`. Should the checks list include all three rules even when an earlier rule causes refusal?

**Options:**
- A. Include all three checks every time, showing which passed and which failed
- B. Stop at the first failing rule and only return checks up to that point
- C. Only include the checks that determine the final decision
- D. Other (please describe)

[Answer]: A
**Why:** The test `test_each_check_says_what_was_compared` iterates over all checks without conditional logic, suggesting all three are always present. This also gives complete visibility for debugging and auditing.



---

## Question 3: Date comparison for deadline (FIN-003)
The rule says "at most max_age_days old" (30 days passes, 31 fails). How should we calculate the age?

**Options:**
- A. Age in days = (today - expense_date).days, then compare: age <= 30 passes
- B. Age in days = (today - expense_date).days, then compare: age < 31 passes (same result)
- C. Use date arithmetic: expense_date >= (today - timedelta(days=30)) passes
- D. Other (please describe)

[Answer]: A
**Why:** Most direct interpretation: calculate how many days old it is, then check if that's at most 30. The test confirms this: expense on 2026-11-09 with today 2026-12-09 is exactly 30 days and passes; 2026-11-08 is 31 days and fails.



---

## Question 4: Manager review vs refusal precedence
If a claim is both over the meal limit AND past the deadline, what should `decided_by` be?

**Options:**
- A. The first check that fails determines the decision: if FIN-001 fails, it's "manager_review" with decided_by ""
- B. Refusal rules (FIN-003, FIN-008) always win over manager_review rules, regardless of check order
- C. Process in order: FIN-001, then FIN-003, then FIN-008; first failure wins
- D. Other (please describe)

[Answer]: C
**Why:** The docstring says "in this order" and the test `test_a_duplicate_wins_over_the_deadline` confirms that later refusal rules can override earlier ones. So we check in order, but a "refused" decision can replace a "manager_review" decision.



---

## Question 5: Expense_date format in claim
The docstring says `expense_date` is "YYYY-MM-DD". Should we assume it arrives as a string and parse it, or might it already be a date object?

**Options:**
- A. It's always a string "YYYY-MM-DD" that we need to parse
- B. It might be either string or date, so handle both
- C. Check the test data to see what format is used
- D. Other (please describe)

[Answer]: C (then implement based on what we find)
**Why:** The tests will show us the actual format. Looking at `test_module4.py`, the claim helper function passes strings like "2026-12-07", so we should parse strings to dates.



---

## Assumptions

1. **Vendor normalization is deterministic:** We'll use `.upper()` for case-insensitivity and `.split().join(" ")` to collapse spaces, which handles leading/trailing/multiple spaces consistently.

2. **Earlier claims format:** The `earlier_claims` list contains dictionaries with at least `vendor` (string) and `expense_date` (string in YYYY-MM-DD format).

3. **Meal limit lookup failure:** If `claim["grade"]` is not in `rules["meal_limit"]`, we treat it as "no known limit" and go to manager_review.

4. **Check names are descriptive:** Each check's `name` field should clearly describe what rule is being applied (e.g., "Meal limit for grade", "Claim age deadline", "Duplicate detection").

5. **Checked field content:** The `checked` field should show the actual values compared, like "₹2600 against limit of ₹2500 for grade 3" to make audit trails meaningful.
