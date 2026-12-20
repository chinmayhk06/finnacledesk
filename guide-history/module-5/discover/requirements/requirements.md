# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that make manager approval links secure and atomic. Each link carries an HMAC-SHA256 signature that prevents forgery, and the database enforces "first click wins" so only one decision is ever recorded, even if the manager clicks twice or two requests arrive simultaneously.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function creates a signature using HMAC-SHA256:
- **Input:** A string payload and a bytes key
- **Output:** 64 lowercase hexadecimal characters
- **Implementation:** Use Python's `hmac` and `hashlib` modules
- **Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns the expected hash; different payloads or keys produce different signatures

### FR2: Token Assembly
The `make_token(claim_id, decision, expires_at, key)` function assembles a complete token:
- **Format:** `claim_id.decision.expires_at.signature` (four parts separated by dots)
- **Signature:** Made by calling `sign()` on the first three parts joined by dots
- **Example:** `EXP-0035.approve.1795755245.c4cc7040...`
- **Test:** The token has four dot-separated parts; `check_token()` accepts it as valid

### FR3: Token Validation
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)`:
- **Outcome "invalid":** Wrong format (not `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`), or the signature doesn't match when recomputed. Return `("invalid", "", "")`.
- **Outcome "expired":** Valid signature but `now >= expires_at`. Return `("expired", claim_id, decision)`.
- **Outcome "ok":** Valid signature and not expired. Return `("ok", claim_id, decision)`.
- **Security:** Compare signatures with `hmac.compare_digest()`, never `==`, so timing doesn't leak information about how many characters matched.
- **Test:** A good token returns "ok"; changing any character, using another key, or passing the expiry time causes the right refusal

### FR4: Atomic Decision Recording
The `record_decision(conn, claim_id, new_status)` function records the manager's decision only if the claim is still waiting:
- **Return:** `True` if this was the first click (decision recorded), `False` if someone already decided (nothing changed)
- **Implementation:** One UPDATE with a WHERE clause that includes `status = 'manager_review'`. The row count (0 or 1) determines the return value.
- **Atomicity:** No separate read-then-write; the UPDATE's WHERE clause guards the change.
- **Transaction:** This function does NOT commit. The caller (`approvals.py`) manages the transaction.
- **Test:** The first call records the decision and returns `True`; a second call with any decision returns `False` and changes nothing

## Guardrails

### G1: Signature Timing-Attack Protection
**Risk:** A naive string comparison (`==`) reveals how many characters of a forged signature matched, through the time the comparison takes.  
**Enforcement:** Always use `hmac.compare_digest()` to compare signatures. This function runs in constant time regardless of where the mismatch occurs.  
**Verification:** Code review in `check_token()` confirms `hmac.compare_digest()` is used.

### G2: Race-Condition-Free Decision Recording
**Risk:** If two clicks arrive at the same moment, a read-then-write pattern could let both pass the read ("status is still manager_review") and both write, recording two decisions.  
**Enforcement:** Use one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. SQLite's row locking ensures only one UPDATE succeeds.  
**Verification:** Code review in `record_decision()` confirms one UPDATE with the status check in the WHERE clause, and no separate SELECT.

### G3: Secret Key Never Exposed
**Risk:** Logging or printing the key could leak it to logs, terminals, or version control.  
**Enforcement:** The four functions never print, log, or commit the key. The key is passed as a parameter, not read from a file, keeping these functions pure. `data/approval.key` is already in `.gitignore`.  
**Verification:** Code review confirms no print, log, or file write in the four functions. The finish checklist confirms the key is not staged for commit.

## How Requirements Are Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Signature | `test_the_signature_is_hmac_sha256_in_hex()` | Known payload produces expected hash; different inputs produce different hashes; output is 64 hex chars |
| FR2: Token assembly | `test_a_good_link_works()` | Token has four dot-separated parts; passes validation |
| FR3: Token validation - valid | `test_a_good_link_works()` | Returns `("ok", claim_id, decision)` |
| FR3: Token validation - forged | `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()` | Returns `("invalid", "", "")` |
| FR3: Token validation - malformed | `test_a_badly_formed_token_is_refused()` | Returns `("invalid", "", "")` |
| FR3: Token validation - expired | `test_an_expired_link_is_refused()` | Returns `("expired", claim_id, decision)` |
| FR4: First click | `test_the_first_click_records_the_decision()` | Returns `True`; status and decided_by are updated |
| FR4: Second click | `test_a_second_click_changes_nothing()` | Returns `False`; status unchanged |
| FR4: Non-waiting claim | `test_a_claim_that_is_not_waiting_is_never_changed()` | Returns `False`; status unchanged |
| G1: Timing safety | Code review | `hmac.compare_digest()` used, not `==` |
| G2: Race freedom | Code review | One UPDATE with guarded WHERE, no separate read |
| G3: Key secrecy | Code review + git check | No print/log/commit of key; key not staged |

## Success Criteria
1. `uv run pytest tests/test_module5.py` passes all tests
2. `uv run pytest` passes all tests from earlier modules too
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved"; running it again prints "Decision already recorded"
5. `uv run check.py` passes every line
