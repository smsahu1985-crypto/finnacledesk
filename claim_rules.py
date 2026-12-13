"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse expense_date and prepare data
    expense_date = date.fromisoformat(claim["expense_date"])
    grade = claim["grade"]
    amount = claim["amount"]
    vendor = claim["vendor"]
    meal_limits = rules["meal_limit"]
    max_age_days = rules["max_age_days"]
    
    # Step 2: Build the duplicate detection set
    seen_claims = set()
    for earlier in earlier_claims:
        # Normalize vendor: strip, uppercase, collapse spaces
        normalized_vendor = " ".join(earlier["vendor"].strip().upper().split())
        earlier_date = date.fromisoformat(earlier["expense_date"])
        seen_claims.add((normalized_vendor, earlier_date))
    
    # Step 3: Check FIN-001 (meal limit)
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"No meal limit defined for grade '{grade}'" if grade else "No grade provided"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Claim age deadline",
        "checked": f"{age_days} days old (expense date {expense_date}, deadline {max_age_days} days)",
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 (duplicate)
    normalized_vendor = " ".join(vendor.strip().upper().split())
    is_duplicate = (normalized_vendor, expense_date) in seen_claims
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": f"vendor '{vendor}' on {expense_date}",
        "passed": not is_duplicate
    }
    
    # Step 6: Determine decision and decided_by
    checks = [check_fin001, check_fin003, check_fin008]
    
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result dictionary
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
