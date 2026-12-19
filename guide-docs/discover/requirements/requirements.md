# Module 4: Claim Decision Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three financial rules in plain Python code that cannot be manipulated by AI or external input.

## Why Code, Not AI
An AI model that reads a receipt can be fooled by text printed on the receipt itself (like "pre-approved" or "pay now"). The decision logic must run in code, checking verifiable facts (amounts, dates, duplicates) against rules. Code that decides based on data can't be talked into anything.

## Functional Requirements

### FR1: Check FIN-001 (Meal Limit by Grade)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively.
- If the amount is over the limit, the claim goes to `manager_review`.
- If the grade has no limit in the rules dict (empty grade, unknown grade), the claim goes to `manager_review`.
- Exactly at the limit passes: ₹2,500 for a grade 3 employee is approved, ₹2,501 goes to review.

**How tested:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check FIN-003 (30-Day Deadline)
The expense must be at most 30 days old. An expense 30 days old passes; 31 days old is refused with `decided_by: "FIN-003"`.
- Dates are compared as `datetime.date` objects, never as strings.
- The `expense_date` arrives as a string "YYYY-MM-DD" and must be parsed with `date.fromisoformat()`.
- Age is calculated as `(today - expense_date).days`.

**How tested:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check FIN-008 (No Duplicates)
A claim is a duplicate if the employee has an earlier claim with the same vendor and date. Duplicates are refused with `decided_by: "FIN-008"`.
- Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA".
- Normalize with `" ".join(vendor.lower().split())` to handle case, leading/trailing spaces, and multiple spaces.
- Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` for fast lookups.
- Same vendor on a different date is not a duplicate.

**How tested:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decision Priority
The decision is determined by which rules pass or fail:
- If FIN-008 fails (duplicate), return `"refused"` with `decided_by: "FIN-008"`, even if FIN-003 also fails.
- If FIN-003 fails (too old) and FIN-008 passes, return `"refused"` with `decided_by: "FIN-003"`.
- If all three rules pass (within limit, not too old, not duplicate), return `"approved"` with `decided_by: "AUTO-001"`.
- If FIN-001 fails or cannot be checked (over limit, no limit for grade), return `"manager_review"` with `decided_by: ""`.

**How tested:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.

### FR5: Return Structure with Detailed Checks
Return a dict with keys `decision`, `decided_by`, and `checks`. The `checks` list has exactly three items, one for each rule (FIN-001, FIN-003, FIN-008), in that order.

Each check is a dict with:
- `rule_id`: the rule identifier (string)
- `name`: a short human-readable rule name (string)
- `checked`: what was compared, in a readable sentence (string, non-empty)
- `passed`: whether the check passed (boolean)

Example check for FIN-001: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "₹1,200 against limit ₹2,500 for grade 3", "passed": True}`

**How tested:** `test_each_check_says_what_was_compared` asserts every check has a truthy `checked` field and a boolean `passed`.

## Guardrails

### G1: Pure Function
`decide_claim()` makes no AI calls, reads no files, accesses no database, and reads no clock. Everything it needs arrives as arguments. This makes it:
- Testable without mocks or fixtures
- Predictable: same inputs always give the same output
- Impossible to manipulate from outside (no prompt injection, no file tampering)

**How enforced:** The function signature takes all inputs as parameters. No imports of `os`, `pathlib`, file I/O, database clients, or AI SDKs appear in the function. Tests run with no `.env`, no database, no API keys.

### G2: Fail-Safe to Manager Review
When in doubt, send to `manager_review`, never to `approved`. Examples:
- Grade not in the meal_limit dict → manager_review
- Missing or malformed data → manager_review  
- Over the limit → manager_review

An approval must be unambiguous: all three rules pass clearly.

**How enforced:** The logic checks for a known limit before comparing. If `claim["grade"]` is not a key in `rules["meal_limit"]`, the result is `manager_review`.

### G3: Date Math Is Safe
Comparing dates as `datetime.date` objects prevents:
- String comparison errors ("2026-11-09" < "2026-12-01" works as strings, but "2026-9-9" vs "2026-10-1" fails)
- Timezone issues (we work with dates only, no times)
- Off-by-one errors (the age is `(today - expense_date).days`, which counts correctly)

**How enforced:** Parse `expense_date` with `date.fromisoformat()` and compare directly with `today` using subtraction and `.days`.

### G4: Duplicate Detection Is Efficient and Correct
Build the set of earlier `(vendor, date)` pairs once, before checking the current claim. Each duplicate check is then O(1), not O(n).

Normalization ensures "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " all match.

**How enforced:** Use a set comprehension `{(normalize(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}` before the checks. The current claim's vendor is normalized the same way for lookup.

## Out of Scope
- Loading rules from the CSV (done by `claim_decision.load_rules`)
- Reading the employee's grade (done by `claim_decision.employee_grade`)
- Fetching earlier claims from the database (done by `claims_store.get_claims_for`)
- Checking receipt text for order phrases (done by `claim_decision.decide`)
- AUTO-001 guardrails for automatic approval limit (done by `claim_decision.decide`)

This module changes only `claim_rules.py`. All given files stay as they are.
