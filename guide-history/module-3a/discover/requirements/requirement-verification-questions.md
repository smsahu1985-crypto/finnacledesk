# Requirement Verification Questions - Module 3a

## Question 1: Which fields should the tool return?
The CSV has 9 columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should all of them be returned, or should some be excluded?

**A.** Return all 9 fields exactly as they appear in the CSV.  
**B.** Return only the 8 fields the test checks: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on (exclude decided_by).  
**C.** Return all fields but rename or reformat some (e.g., convert amount to float).  
**D.** Other (please describe):

**Recommended:** A — Return all fields. The test checks 8 fields but doesn't assert that decided_by is absent, so including it is safer and gives the AI model more context.

**Assumption:** The CSV structure is stable and all fields are safe to expose to employees viewing their own claims.

[Answer]: A

---

## Question 2: How should "newest first" be determined?
Claims should be sorted newest first. Which date field determines "newest"?

**A.** Sort by submitted_on (when the claim was submitted), descending.  
**B.** Sort by expense_date (when the expense occurred), descending.  
**C.** Sort by claim_id (assuming higher IDs are newer), descending.  
**D.** Other (please describe):

**Recommended:** A — submitted_on is when the employee filed the claim, which is what "newest claim" typically means in a claims system. The test for E012 expects ["EXP-0031", "EXP-0027"], and EXP-0031 has submitted_on 2026-12-02 vs EXP-0027 with 2026-11-21, confirming this.

**Assumption:** submitted_on is always present and in a sortable format (YYYY-MM-DD).

[Answer]: A

---

## Question 3: Error message when asker is missing
If `asker_id` is not in the request meta, what error message should be raised?

**A.** A generic message: "Missing asker"  
**B.** A descriptive message: "No asker_id in request metadata"  
**C.** A security-focused message: "Unauthorized: asker identification required"  
**D.** Other (please describe):

**Recommended:** B — The test checks that "asker" appears in the message (lowercase), so "No asker_id in request metadata" is clear for debugging and passes the test.

**Assumption:** This error only occurs during development or testing; in production, the desk always provides asker_id.

[Answer]: A

---

## Question 4: Empty result for unknown employees
If the asker_id is valid but the employee has no claims (or doesn't exist in the CSV), what should the tool return?

**A.** An empty list: `[]`  
**B.** An error message explaining the employee wasn't found.  
**C.** A JSON object with a message: `{"claims": [], "message": "No claims found"}`  
**D.** Other (please describe):

**Recommended:** A — The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`, so return an empty list.

**Assumption:** An employee with no claims is a normal state, not an error.

[Answer]: A

---

## Question 5: Date format in the output
The CSV has dates as YYYY-MM-DD strings. Should they be returned as strings or converted to a different format?

**A.** Return as strings in YYYY-MM-DD format, exactly as in the CSV.  
**B.** Convert to ISO 8601 format with time: YYYY-MM-DDTHH:MM:SSZ.  
**C.** Convert to epoch timestamps (integers).  
**D.** Other (please describe):

**Recommended:** A — The test checks `claim["expense_date"] == "2026-12-07"`, expecting a string in YYYY-MM-DD format. The description should tell the model this format.

**Assumption:** The CSV dates are well-formed and don't need validation.

[Answer]: A

---

## Question 6: Amount format in the output
The CSV has amounts as integers (e.g., 650, 4200). Should they be returned as integers or converted to floats/formatted strings?

**A.** Return as integers, exactly as in the CSV (e.g., 4200 means ₹4200).  
**B.** Convert to floats (e.g., 4200.0).  
**C.** Format as currency strings (e.g., "₹4,200.00").  
**D.** Other (please describe):

**Recommended:** A — Integers are simpler and match the CSV. The description should clarify that amounts are in rupees (integer values).

**Assumption:** All amounts are whole rupees (no paise/cents), and the CSV is consistent.

[Answer]: A
