# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (modify)
Implement the four empty functions in order of dependency:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use `hmac.new()` with `hashlib.sha256`
   - Encode payload as UTF-8
   - Return hexdigest (automatically lowercase)

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Join claim_id, decision, and expires_at with dots
   - Call `sign()` on this payload
   - Append signature as the fourth part

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Split token by dots, verify exactly 4 parts
   - Validate claim_id matches `EXP-\d+` pattern using regex
   - Validate decision is "approve" or "reject"
   - Validate expires_at is all digits
   - Validate signature is exactly 64 hex characters
   - Reconstruct payload from first three parts and verify signature using `hmac.compare_digest()`
   - Check expiry: if `now >= int(expires_at)`, return ("expired", claim_id, decision)
   - If signature or format invalid, return ("invalid", "", "")
   - If all checks pass, return ("ok", claim_id, decision)

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute single UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Check `cursor.rowcount` to determine if update occurred
   - Return True if rowcount == 1 (first click), False otherwise
   - Don't commit

## Tests to Write

No new test files needed. The module tests are already provided in `tests/test_module5.py` (locked).

## Test Strategy

1. Run `uv run pytest tests/test_module5.py` to verify all unit tests pass
2. Run `uv run pytest` to ensure earlier modules still work
3. Run `uv run approvals.py list` to verify integration with the approval system
4. Run `uv run approvals.py decide "<link>"` twice to test first-click and second-click behavior
5. Run `uv run check.py` to verify no issues with code quality or secrets

## What We Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or printing of the secret key
- Implement transaction management in `record_decision()` (caller handles this)
- Add web interface code (already provided in `approval_pages.py`)
- Create the secret key file (approvals.py handles this automatically)
- Modify the token format (specified in docstrings)

## Implementation Order

1. Import required modules (`hmac`, `hashlib`, `re`) at top of `links.py`
2. Implement `sign()` - foundational function
3. Implement `make_token()` - depends on `sign()`
4. Implement `check_token()` - depends on `sign()`, most complex validation logic
5. Implement `record_decision()` - independent database operation
6. Run tests after each function to catch issues early
