# Module 4: Execution Plan

## Files to Change
1. **`claim_rules.py`** — Fill in the `decide_claim()` function body (currently raises `NotImplementedError`).

## Files That Will Not Change
- `claim_decision.py` — given, already gathers inputs and calls decide_claim
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` — given
- `tests/test_module4.py` — locked, cannot change
- All other existing files

## What I Will Build

### 1. Implement `decide_claim()` in `claim_rules.py`
The function takes four arguments and returns a dict. Inside the function:

**Step 1a: Build the duplicate detection set**
- Create a set of `(normalized_vendor, date)` tuples from `earlier_claims`
- Normalize each vendor with `" ".join(vendor.lower().split())`
- Parse each `expense_date` string with `date.fromisoformat()`
- Result: `earlier_set = {(normalize(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}`

**Step 1b: Parse the current claim's expense date**
- Convert `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`

**Step 1c: Run the three checks**
Create three check dicts, one for each rule:

- **FIN-001 check:** Look up `claim["grade"]` in `rules["meal_limit"]`. If found, compare `claim["amount"]` ≤ limit. If not found, the check fails. Record what was compared (the amount, the limit or "no limit", and the grade).

- **FIN-003 check:** Calculate age as `(today - expense_date).days`. Compare against `rules["max_age_days"]`. Passes if age ≤ 30. Record what was compared (the age, the deadline).

- **FIN-008 check:** Normalize `claim["vendor"]` the same way as the set. Check if `(normalized_vendor, expense_date)` is in `earlier_set`. Passes if NOT in the set. Record what was compared (vendor, date, whether a duplicate was found).

**Step 1d: Determine the decision**
Apply the priority logic from FR4:
- If FIN-008 fails: return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- Else if FIN-003 fails: return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- Else if FIN-001 fails or couldn't be checked (no limit for grade): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- Else (all pass): return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

## Tests I Will Run
1. **`uv run pytest tests/test_module4.py`** — the locked tests for this module (12 tests)
2. **`uv run pytest`** — all tests, including earlier modules
3. **`uv run check.py`** — style and type checks
4. **Manual test with the chat route:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` → expect "Approved automatically (AUTO-001)"

## What I Will Not Do
- Change any given files
- Add AUTO-001 logic inside `decide_claim()` (that's in `claim_decision.decide()`)
- Load rules from CSV (done by `claim_decision.load_rules()`)
- Query the database (done by `claims_store.get_claims_for()`)
- Read the employee CSV (done by `claim_decision.employee_grade()`)
- Create new test files (unless I want extra tests beyond the locked ones)

## Verification Strategy
After implementing:
1. Run the module 4 tests to verify the three rules work correctly
2. Run all tests to ensure nothing broke in earlier modules
3. Run the check script to verify code style
4. Test through the actual claim flow with RC-14 to confirm end-to-end behavior

This is a small, focused change: one function in one file.
