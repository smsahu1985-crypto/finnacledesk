# Requirement Verification Questions - Module 5

## Question 1: Token expiry interpretation
When checking if a token is expired, should a token that expires exactly at the current time (expires_at == now) be considered expired or still valid?

**Options:**
- A) Expired (now >= expires_at means expired)
- B) Still valid (now > expires_at means expired)
- C) Other (please describe)

[Answer]: A) Expired (now >= expires_at means expired). The docstring says "expired (now is at or after the expiry)", and treating the boundary as expired is the safer choice for security (links expire promptly rather than lingering).

---

## Question 2: Invalid token parts - claim ID format
When validating a token, should we strictly validate the claim ID format (must match pattern like EXP-0035)?

**Options:**
- A) Yes, validate claim_id matches pattern EXP-\d+
- B) No, accept any non-empty claim_id
- C) Other (please describe)

[Answer]: A) Yes, validate claim_id matches pattern EXP-\d+. The docstring explicitly states "claim IDs look like EXP-0035" as part of the form validation, and the test pattern and approvals.py show this format consistently.

---

## Question 3: Error handling in record_decision
If record_decision encounters a database error (e.g., claim_id doesn't exist in table), should it:

**Options:**
- A) Let the exception propagate (caller handles it)
- B) Catch and return False
- C) Catch and return True
- D) Other (please describe)

[Answer]: A) Let the exception propagate (caller handles it). The docstring doesn't mention error handling, and the caller (approvals.py) wraps this in a try-except that rolls back on "BaseException", so letting exceptions propagate gives the caller full control.

---

## Assumptions I'm making

1. **Signature encoding**: The payload for signing will be UTF-8 encoded (as stated in sign() docstring).

2. **Decision values**: Only "approve" and "reject" are valid decision values (as shown in the token pattern and DECISIONS dict in approvals.py).

3. **Expiry format**: The expiry is always a valid integer timestamp in seconds since Unix epoch (as shown in token pattern and usage).

4. **Case sensitivity**: The signature hex should be lowercase (as stated: "64 lower-case hexadecimal characters").

5. **Status values**: The new_status passed to record_decision will be "approved" or "rejected" (the mapped values from DECISIONS dict), not the original "approve"/"reject" from the token.

6. **Thread safety**: SQLite's row locking and the guarded UPDATE WHERE clause are sufficient for concurrent access; no additional Python-level locking is needed.
