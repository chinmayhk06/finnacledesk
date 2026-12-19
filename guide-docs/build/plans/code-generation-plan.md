# Module 4: Code Generation Plan

## File: `claim_rules.py`

### Step 1: Create helper function to normalize vendor names
- [x] Add `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Implementation: `return " ".join(vendor.lower().split())`
- [x] Why: Keeps the normalization logic in one place, used twice (building the set and checking the claim)

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create `earlier_set`
- [x] Use set comprehension: `{(_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}`
- [x] Why: One pass through earlier_claims, then O(1) duplicate lookups

### Step 3: Parse the claim's expense date
- [x] Parse `claim["expense_date"]` to a date object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Why: Needed for both the duplicate check and the age calculation

### Step 4: Create FIN-001 check (meal limit)
- [x] Get the grade: `grade = claim["grade"]`
- [x] Look up limit: `limit = rules["meal_limit"].get(grade)`
- [x] If limit exists: `passed = claim["amount"] <= limit`
- [x] Build checked string: include the amount, the limit (or "no limit for grade"), and the grade
- [x] Example: `"₹1,200 against limit ₹2,500 for grade 3"` or `"₹1,200, no limit for grade ''"`
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": True/False}`

### Step 5: Create FIN-003 check (deadline)
- [x] Calculate age: `age_days = (today - expense_date).days`
- [x] Get max age: `max_age = rules["max_age_days"]`
- [x] Check: `passed = age_days <= max_age`
- [x] Build checked string: include the age and the deadline
- [x] Example: `"2 days old, deadline 30 days"` or `"31 days old, deadline 30 days"`
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Expense age", "checked": "...", "passed": True/False}`

### Step 6: Create FIN-008 check (duplicate)
- [x] Normalize current claim's vendor: `norm_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if `(norm_vendor, expense_date)` is in `earlier_set`
- [x] Check: `passed = (norm_vendor, expense_date) not in earlier_set`
- [x] Build checked string: include the vendor, date, and whether it's a duplicate
- [x] Example: `"Cafe Aroma on 2026-12-07, not a duplicate"` or `"Cafe Aroma on 2026-12-07, duplicate found"`
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "No duplicate", "checked": "...", "passed": True/False}`

### Step 7: Gather checks into a list
- [x] Create `checks = [fin001_check, fin003_check, fin008_check]`
- [x] Why: The return structure expects them in this order

### Step 8: Determine the decision using priority logic
- [x] If FIN-008 failed: `return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed: `return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if FIN-001 failed or limit is None: `return {"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] Else (all three passed): `return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- [x] Why: This order matches the test expectations and the requirements (duplicate > deadline > limit issue)

### Step 9: Remove the NotImplementedError line
- [x] Delete `raise NotImplementedError("Module 4: fill in decide_claim()")`

## Implementation Notes

**Date handling:** Both `expense_date` from the claim and dates from `earlier_claims` arrive as strings "YYYY-MM-DD". Parse them all with `date.fromisoformat()`.

**Rupee symbol:** Use `₹` (Unicode) for the checked strings, matching the style in `claim_decision.py`. Format amounts as integers if they're whole numbers: `f"₹{amount:,.0f}"` if `amount == int(amount)` else `f"₹{amount:,.2f}"`.

**Edge cases handled:**
- Empty `earlier_claims`: the set is empty, so no duplicates are found (correct behavior)
- Empty or unknown grade: `limit` will be `None`, so the check fails and goes to manager_review
- Exactly at the limit: `amount <= limit` passes (not `amount < limit`)

**Why this structure:** Each step is independently testable. The checks are built first, then the decision logic reads them. The normalization function is reusable and clear.
