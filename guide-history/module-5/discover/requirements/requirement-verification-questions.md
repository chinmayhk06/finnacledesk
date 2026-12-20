# Module 5: Requirements Verification Questions

## Question 1: Signature algorithm details
The docstring says HMAC-SHA256 as 64 hex characters. Should the hex output be lowercase, uppercase, or either?

**Options:**
- A. Lowercase only (the test uses lowercase)
- B. Uppercase only
- C. Either lowercase or uppercase
- D. Other (please describe)

**Recommended:** A. Lowercase only  
**Reason:** The test expects `c4cc7040...` (lowercase), and consistency helps.

**[Answer]:**A


## Question 2: Token validation strictness
When checking the token format, how strict should the claim ID validation be? The pattern shows `EXP-\d+`.

**Options:**
- A. Accept only `EXP-` followed by digits (e.g., EXP-0035)
- B. Accept any non-empty string before the first dot
- C. Accept claim IDs from the database only (requires a lookup)
- D. Other (please describe)

**Recommended:** A. Accept only `EXP-` followed by digits  
**Reason:** The docstring explicitly says "claim IDs look like EXP-0035", and `approvals.py` uses `TOKEN_PATTERN = re.compile(r"(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})")`.

**[Answer]:**A


## Question 3: Expiry timestamp bounds
The pattern in `approvals.py` shows `\d{1,12}` for the expiry. Should we enforce this exact range?

**Options:**
- A. Accept 1 to 12 digits exactly (matches the regex in approvals.py)
- B. Accept any integer that fits in Python's int
- C. Accept only positive integers
- D. Other (please describe)

**Recommended:** A. Accept 1 to 12 digits exactly  
**Reason:** Matches the validation pattern already in `approvals.py`, ensuring consistency.

**[Answer]:**A


## Question 4: Empty or whitespace tokens
How should `check_token()` handle empty strings, None, or whitespace-only tokens?

**Options:**
- A. Return `("invalid", "", "")` for all of these
- B. Strip whitespace first, then validate
- C. Raise an exception
- D. Other (please describe)

**Recommended:** A. Return `("invalid", "", "")` for all of these  
**Reason:** The test includes `check_token("", ...)` expecting invalid, and `approvals.py` already does `(token or "").strip()` before passing it to your function.

**[Answer]:**A


## Question 5: Database transaction handling in record_decision
The rule says `record_decision()` doesn't commit. Should it handle exceptions, or let them bubble up?

**Options:**
- A. Let exceptions bubble up (the caller manages the transaction)
- B. Catch exceptions and return False
- C. Catch exceptions and re-raise them after cleanup
- D. Other (please describe)

**Recommended:** A. Let exceptions bubble up  
**Reason:** `approvals.py`'s `decide()` function wraps the call in BEGIN/COMMIT/ROLLBACK, so it owns error handling. Your function should stay simple.

**[Answer]:**A


## Assumptions

1. **The key is always 32 bytes:** `approvals.py` creates a 32-byte key with `secrets.token_bytes(32)`, and the test uses `KEY = b"k" * 32`.

2. **Decision values are "approve" or "reject" only:** The token pattern enforces this, and `DECISIONS = {"approve": "approved", "reject": "rejected"}` in `approvals.py` maps them.

3. **The new_status parameter in record_decision is already the final status:** The caller passes "approved" or "rejected", not "approve" or "reject".

4. **Expiry comparison is at-or-after:** A token expires when `now >= expires_at`, meaning the boundary second counts as expired.

5. **No logging or printing inside the four functions:** The rules say "Never print, log or commit the key," and keeping these functions silent lets the caller control output.
