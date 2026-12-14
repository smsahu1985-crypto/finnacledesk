# Code Generation Plan - Module 5

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py  
- [x] Add `import re` at the top of links.py

## Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest (automatically lowercase)

## Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Create payload by joining claim_id, decision, and str(expires_at) with dots
- [x] Call sign(payload, key) to get the signature
- [x] Return payload + "." + signature

## Step 4: Implement check_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Split token by "." and verify exactly 4 parts; return ("invalid", "", "") if not
- [x] Extract claim_id, decision, expires_str, and provided_signature from parts
- [x] Validate claim_id matches regex pattern `^EXP-\d+$`; return ("invalid", "", "") if not
- [x] Validate decision is "approve" or "reject"; return ("invalid", "", "") if not
- [x] Validate expires_str is all digits; return ("invalid", "", "") if not
- [x] Validate provided_signature is exactly 64 characters and all hex; return ("invalid", "", "") if not
- [x] Reconstruct payload from first three parts (claim_id.decision.expires_str)
- [x] Compute expected_signature using sign(payload, key)
- [x] Compare signatures using hmac.compare_digest(expected_signature, provided_signature)
- [x] If signatures don't match, return ("invalid", "", "")
- [x] Convert expires_str to integer and check if now >= expires_at
- [x] If expired, return ("expired", claim_id, decision)
- [x] If all checks pass, return ("ok", claim_id, decision)

## Step 5: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE query: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Pass parameters: (new_status, "manager", claim_id, "manager_review")
- [x] Get the cursor from the execute result
- [x] Check cursor.rowcount
- [x] Return True if rowcount == 1, False otherwise
- [x] Do not call conn.commit()

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass

## Step 7: Integration testing
- [x] Run `uv run approvals.py list` to check if RC-10 claim is waiting
- [x] If no claim waiting, file RC-10: run `uv run ask.py --receipt receipts/RC-10.png --as E013` then `uv run ask.py "Yes, file it" --as E013`
- [x] Run `uv run approvals.py list` again and copy an Approve link
- [x] Run `uv run approvals.py decide "<approve-link>"` and verify output is "Decision recorded: approved"
- [x] Run the same decide command again and verify output is "Decision already recorded"

## Step 8: Final checks
- [x] Run `uv run check.py` and verify every line passes
- [x] Verify git status shows only links.py changed in application code
