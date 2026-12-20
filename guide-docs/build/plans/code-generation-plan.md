# Module 5: Code Generation Plan

This plan implements four functions in `links.py` to create and validate signed approval links with atomic decision recording.

## Steps

### Step 1: Implement `sign(payload, key)`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Convert the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as 64 lowercase hex characters using `.hexdigest()`
- [x] **Why this way:** `hexdigest()` returns lowercase by default; this matches the test expectation

### Step 2: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Join the first three parameters with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"` (four dot-separated parts)
- [x] **Why this way:** Simple concatenation; the signature covers exactly the first three parts

### Step 3: Implement `check_token(token, key, now)`
- [x] Import `re` at the top for regex matching
- [x] Handle edge cases: if token is None or empty, return `("invalid", "", "")`
- [x] Split the token on dots: expect exactly 4 parts
- [x] Use regex `^EXP-\d+$` to validate claim_id
- [x] Check decision is "approve" or "reject"
- [x] Use regex `^\d{1,12}$` to validate expiry (1-12 digits)
- [x] Use regex `^[0-9a-f]{64}$` to validate signature (exactly 64 hex chars)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Recompute the expected signature: `sign(f"{claim_id}.{decision}.{expiry}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry to int and check if `now >= expiry`; if so, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`
- [x] **Why this way:** Early validation rejects bad input fast; `compare_digest` prevents timing attacks; checking expiry last ensures we only report "expired" for genuinely valid but old tokens

### Step 4: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, 'manager', claim_id, 'manager_review')`
- [x] Get the cursor from `conn.execute()`
- [x] Check `cursor.rowcount`: if 1, return `True`; if 0, return `False`
- [x] Do NOT call `conn.commit()`
- [x] **Why this way:** The WHERE clause guards the update (only changes rows with status='manager_review'); rowcount tells us if we won the race; not committing lets the caller manage the transaction boundaries

### Step 5: Run the tests
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all 9 tests pass
- [x] Run `uv run pytest` and confirm no regressions in earlier modules
- [x] Run `uv run check.py` and confirm no linting errors

### Step 6: Test with the approvals command
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] If no claims are waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
- [x] Copy an Approve link from the list output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

## Key Implementation Details

**Timing-attack protection in `check_token()`:**
Using `hmac.compare_digest()` instead of `==` ensures the comparison takes constant time. If we used `==`, Python would stop at the first mismatched character, and an attacker could measure how long the comparison took to deduce how many characters they got right.

**Race-condition prevention in `record_decision()`:**
The single UPDATE with `WHERE status = 'manager_review'` is atomic. SQLite locks the row during the UPDATE, so if two requests arrive simultaneously, only one UPDATE will find `status = 'manager_review'` and change it. The other will find the status already changed and return 0 for rowcount, telling us this wasn't the first click.

**No transaction management in `record_decision()`:**
The caller (`approvals.py`) wraps the call in `BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`. We don't commit here because the caller might want to do other work in the same transaction (like updating the `approval_requests` table), and rolling back on error needs to happen at the transaction boundary.

## Expected Line Count
Approximately 50-70 lines total across the four functions (including comments and blank lines for readability).
