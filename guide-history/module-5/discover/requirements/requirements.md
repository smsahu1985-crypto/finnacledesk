# Requirements - Module 5: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that enable the manager to approve or reject expense claims through secure, signed links where only the first decision is recorded, even if the manager clicks twice or two clicks arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function generates an HMAC-SHA256 signature of a payload string using a secret key, returning exactly 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format, that different inputs produce different signatures, and that different keys produce different signatures.

### FR2: Token Creation
The `make_token()` function creates a token in the exact format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**How tested:** `test_a_good_link_works()` verifies the token structure (three dots, correct prefix, and successful validation).

### FR3: Token Validation - Structure and Signature
The `check_token()` function validates a token's structure (claim ID format EXP-\d+, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters) and verifies the signature matches. Invalid tokens return ("invalid", "", ""). Signature comparison uses `hmac.compare_digest()` for constant-time comparison to prevent timing attacks.

**How tested:** `test_a_badly_formed_token_is_refused()` checks malformed inputs. `test_a_changed_letter_is_refused()` verifies any character change invalidates the token. `test_a_link_signed_with_another_key_is_refused()` confirms wrong keys are rejected.

### FR4: Token Validation - Expiry
The `check_token()` function checks if the current time is at or after the token's expiry timestamp. Expired tokens return ("expired", claim_id, decision). Valid, non-expired tokens return ("ok", claim_id, decision).

**How tested:** `test_an_expired_link_is_refused()` verifies that tokens expire at exactly the expiry time (now >= expires_at).

### FR5: First Click Wins - Atomic Decision Recording
The `record_decision()` function records a manager's decision only if the claim's status is still 'manager_review', using a single UPDATE statement with WHERE clause `status = 'manager_review'`. The function returns True if a row was updated (first click) or False if no row matched (already decided). It never commits; the caller owns the transaction.

**How tested:** `test_the_first_click_records_the_decision()` verifies the first click updates the status and decided_by. `test_a_second_click_changes_nothing()` confirms a second click returns False and doesn't change the database. `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims with other statuses are not modified.

## Guardrails

### G1: Signature Forgery Protection
**What must never happen:** An attacker must not be able to forge a valid token by guessing or computing a signature without the secret key.

**How code enforces it:** HMAC-SHA256 is a cryptographically secure message authentication code. The secret key (32 random bytes) is stored in `data/approval.key` with owner-only permissions (0o600) and is never logged, printed, or exposed. Any change to the token invalidates the signature.

### G2: Timing Attack Prevention
**What must never happen:** The time taken to compare signatures must not reveal information about which characters matched, as this could allow an attacker to gradually guess a valid signature.

**How code enforces it:** All signature comparisons use `hmac.compare_digest()`, which compares every byte regardless of early mismatches, ensuring constant time and preventing timing-based attacks.

### G3: Race Condition Prevention
**What must never happen:** Two simultaneous clicks (Approve and Reject, or Approve twice) must not both record decisions, leaving the claim in an inconsistent state.

**How code enforces it:** The database UPDATE uses a guarded WHERE clause that only matches rows with `status = 'manager_review'`. SQLite's default isolation level ensures this check and update happen atomically within the transaction. Only one click can find and change a matching row; the second returns False immediately.

### G4: Transaction Integrity
**What must never happen:** `record_decision()` must not commit changes independently, which could bypass the caller's error handling or leave partial updates if other operations in the same transaction fail.

**How code enforces it:** `record_decision()` performs only the UPDATE statement and returns. The caller (`approvals.py`) explicitly manages BEGIN/COMMIT/ROLLBACK, allowing it to roll back if record_decision succeeds but a subsequent operation fails.

## Test Coverage

**Unit tests** (`tests/test_module5.py`): All four functions with valid inputs, invalid inputs, boundary cases, and concurrent-access simulation.

**Integration tests** (`uv run approvals.py decide "<link>"`): Full flow from token generation through validation to database update, including second-click behavior.

**System check** (`uv run check.py`): Verifies no secrets are exposed in staged files.
