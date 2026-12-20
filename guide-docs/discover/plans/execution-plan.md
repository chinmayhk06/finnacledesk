# Module 5 Execution Plan

## Scope
This module fills in four empty functions in `links.py`. No other files change. The module's prompt says "Change only `links.py`", and the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) already work and are locked.

## Files to Change

### `links.py`
Four functions to implement, in this order:

1. **`sign(payload, key)`** - Foundation function
   - Use `hmac.new()` with `hashlib.sha256`
   - Convert the payload string to UTF-8 bytes
   - Return the digest as lowercase hex using `.hexdigest()`
   - **Why first:** The other functions depend on this

2. **`make_token(claim_id, decision, expires_at, key)`** - Token assembly
   - Join the first three parameters with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on that string
   - Append the signature as the fourth part
   - **Why second:** `check_token()` will need to replicate this logic

3. **`check_token(token, key, now)`** - Token validation
   - Parse the token into four parts by splitting on dots
   - Validate the format using a regex or manual checks:
     - Claim ID matches `EXP-\d+`
     - Decision is "approve" or "reject"
     - Expiry is 1-12 digits
     - Signature is exactly 64 lowercase hex characters
   - Recompute the signature by calling `sign()` on the first three parts
   - Compare using `hmac.compare_digest()` (never `==`)
   - Check expiry: `now >= int(expires_at)` means expired
   - Return the appropriate tuple based on validation results
   - **Why third:** This completes the signature and token logic before the database work

4. **`record_decision(conn, claim_id, new_status)`** - Atomic database update
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use `cursor.rowcount` to check if a row was updated
   - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
   - Do NOT commit (the caller manages the transaction)
   - **Why last:** This is independent of the signature logic and touches the database

## Tests to Write

No new test files. The locked tests in `tests/test_module5.py` already cover:
- Signature correctness and uniqueness
- Token assembly and validation
- Format rejection (wrong form, changed characters, wrong key)
- Expiry handling
- First-click and second-click behavior
- Race condition protection (non-waiting claims)

## Tests to Run

1. **`uv run pytest tests/test_module5.py`** - Module 5's unit tests
2. **`uv run pytest`** - All tests including earlier modules
3. **`uv run check.py`** - Linting and style checks
4. **`uv run approvals.py list`** - See a real waiting claim with links
5. **`uv run approvals.py decide "<link>"`** - Test decision recording twice

## What We Will Not Do

- **Do not change** `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given and locked)
- **Do not create** new test files (the existing tests are comprehensive)
- **Do not add** logging or print statements in the four functions (guardrail G3)
- **Do not read** `data/approval.key` in `links.py` (the key comes as a parameter)
- **Do not commit** until the student approves after seeing the finish checklist

## Validation Strategy

**Before presenting the code:**
1. Run `uv run pytest tests/test_module5.py` and confirm all tests pass
2. Run `uv run pytest` and confirm no regressions
3. Run `uv run check.py` and confirm no linting errors

**Explain each function's reasoning:**
- Why `hmac.compare_digest()` protects against timing attacks
- Why one guarded UPDATE prevents race conditions
- Why the format validation rejects malformed tokens early

## Estimated Effort
One unit of work: four small functions in one file, approximately 50-70 lines of code total.
