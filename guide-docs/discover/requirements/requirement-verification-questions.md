# Module 4: Requirements Questions

## Q1: Check structure for the three rules
The docstring says each check has `rule_id`, `name`, `checked`, and `passed`. Should I write one check per rule even when a rule doesn't apply (e.g., FIN-008 when earlier_claims is empty), or only checks that were actually performed?

**A.** Write all three checks in every result, even if earlier_claims is empty (the duplicate check would show something like "checked: no earlier claims, duplicate: no")  
**B.** Write only the checks that were meaningful (skip FIN-008 when there are no earlier claims to compare)  
**C.** Always write exactly three checks for the three rules, one per rule (recommended)  
**D.** Other (please describe)

**Recommended:** C — the tests expect three checks with rule_ids ["FIN-001", "FIN-003", "FIN-008"], so we write one check for each rule every time.

[Answer]:C

---

## Q2: When checking for duplicates, how should we handle date formats?
The claim and earlier_claims both have `expense_date`. Should I assume they arrive as:

**A.** Strings in YYYY-MM-DD format, which I parse to date objects (recommended)  
**B.** Already as datetime.date objects  
**C.** Could be either; I should handle both  
**D.** Other (please describe)

**Recommended:** A — the docstring shows expense_date as "YYYY-MM-DD" and claim_decision.py passes them as strings, so I'll parse them with `datetime.date.fromisoformat()`.

[Answer]:A

---

## Q3: What goes in the "checked" field of each check?
Each check needs a "checked" field showing what was compared. Should this be:

**A.** A human-readable sentence like "₹2,500 against limit ₹2,500 for grade 3"  
**B.** A short phrase like "2500 <= 2500 (grade 3)"  
**C.** Just the values like "2500, 2500, grade 3"  
**D.** Other (please describe)

**Recommended:** A — the test `test_each_check_says_what_was_compared` expects `check["checked"]` to be truthy and readable. Looking at claim_decision.py's AUTO-001 checks, they use full sentences like "₹1,200 against the limit of ₹2,000", so I'll match that style.

[Answer]:A

---

## Q4: When a rule fails, should later rules still be checked?
If FIN-001 (meal limit) fails, should I still run FIN-003 and FIN-008 checks and record their results?

**A.** Yes, run all three checks and record all results, even if an early one fails (recommended)  
**B.** No, stop at the first failure  
**C.** Run all three, but mark the decision based on the first failure in order  
**D.** Other (please describe)

**Recommended:** A — the test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` checks `result["checks"][0]["passed"]`, implying all checks are present. This also gives better visibility: a manager can see that a claim failed the meal limit but passed the other rules.

[Answer]:A

---

## Q5: Handling missing or malformed data
If `claim["grade"]` is missing, empty, or not in the rules' meal_limit dict, the result should be:

**A.** "manager_review" with decided_by "" (recommended)  
**B.** "refused" with decided_by "FIN-001"  
**C.** Use a default limit and proceed  
**D.** Other (please describe)

**Recommended:** A — the docstring says "anything not clearly fine goes to 'manager_review', never to 'approved': for example... a grade with no limit known". The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this.

[Answer]:A

---

## Q6: Vendor normalization details
The docstring says vendors match "ignoring capitals and extra spaces". Should I:

**A.** Convert to lowercase and collapse all whitespace to single spaces: `" ".join(vendor.lower().split())` (recommended)  
**B.** Just strip leading/trailing spaces and lowercase  
**C.** Use a regex to normalize all whitespace  
**D.** Other (please describe)

**Recommended:** A — the test shows `"Cafe  Aroma "` (trailing space, double space) matching `"CAFE AROMA"`. Using `" ".join(vendor.lower().split())` handles all cases: it lowercases, strips leading/trailing spaces, and collapses multiple spaces into one.

[Answer]:A

---

## Assumptions

1. **Date parsing:** I assume `expense_date` arrives as a string "YYYY-MM-DD" and `today` arrives as a `datetime.date` object (the function signature shows `today: date`).

2. **Rules structure:** The `rules` dict has exactly the shape shown: `{"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}`.

3. **Earlier claims structure:** Each item in `earlier_claims` has at least `vendor` and `expense_date` keys.

4. **Priority of refusals:** The docstring says a duplicate wins over the deadline ("refused with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline"), so I check in order: FIN-001, FIN-003, FIN-008, but report FIN-008 first if it fails.

5. **Exact at the limit passes:** The test `test_exactly_at_the_meal_limit_passes` shows that amount == limit is approved, so the check is `amount <= limit`, not `amount < limit`.
