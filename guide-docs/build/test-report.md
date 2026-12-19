# Module 3a Test Report

## Implementation Summary

Added the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. The tool:
- Reads expense claims from CSV
- Filters to only the asker's claims using employee_id from request metadata
- Sorts by submitted_on date, newest first
- Returns JSON with all 8 fields per claim
- Has no input parameters (empty Pydantic model)
- Raises clear error if asker_id is missing from metadata

## Test Results

### 1. Unit Tests (pytest)

```
uv run pytest tests/test_module3a.py
```

**Result:**
```
.......                                                                              [100%]
7 passed in 13.40s
```

All 7 tests passed:
- `test_the_tool_exists` - Tool registered with MCP server
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims ordered EXP-0031, EXP-0027
- `test_each_claim_has_the_described_fields` - All 8 fields present, dates formatted YYYY-MM-DD
- `test_the_tool_takes_no_inputs` - Input schema is empty
- `test_a_call_with_no_asker_is_refused` - Error raised when asker missing from metadata
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

### 2. Manual Verification - E017

```
uv run tools_check.py --as E017
```

**Result:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verified:** E017 sees only their own claim (EXP-0033). No claims from other employees.

### 3. Manual Verification - E012

```
uv run tools_check.py --as E012
```

**Result:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verified:** E012 sees both their claims, correctly ordered by submission date (newest first: 2026-12-02 before 2026-11-21).

### 4. Full System Check

```
uv run check.py
```

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================

PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

============================================================

Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Verified:** All existing functionality still works. The new tool doesn't break any of the desk's existing features.

## Security Verification

The key security requirement is enforced:

1. **No employee can see another's claims** - The tool reads `asker_id` from `ctx.request_context.meta` using the existing `asker_id_from()` helper, which uses `getattr()` as required.

2. **Model cannot name an employee** - The input Pydantic model has no fields (just `pass`), so the AI model has no way to pass an employee_id argument.

3. **Missing asker fails clearly** - When asker_id is None, raises `ValueError("Asker ID is required but was not provided in the request.")` before reading any data.

4. **Filtering is correct** - List comprehension filters `all_claims` by matching `claim["employee_id"] == asker`.

## Conclusion

All success criteria met:
- ✅ `uv run pytest tests/test_module3a.py` passes (7/7 tests)
- ✅ `uv run tools_check.py --as E017` lists EXP-0033 only
- ✅ `uv run tools_check.py --as E012` lists E012's claims only (EXP-0031, EXP-0027)
- ✅ `uv run check.py` passes every line (8/8 checks)

The `get_my_expense_claims` tool is complete and ready for integration with the agent in module 3b.

