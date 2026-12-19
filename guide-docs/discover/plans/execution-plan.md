# Module 3a Execution Plan

## Overview

This module adds one tool to the existing MCP server. The work is contained to a single file with a simple, testable implementation.

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` from Python standard library
- Import `Path` from `pathlib` 
- Create an empty Pydantic model `GetMyExpenseClaimsInput` (no fields)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims`
- Inside the function:
  - Read asker_id from context metadata
  - Raise ValueError if asker is None
  - Read and parse `data/expense_claims.csv`
  - Filter rows where employee_id matches asker
  - Sort by submitted_on descending (newest first)
  - Return as JSON list

**Lines affected:** Approximately 40-50 new lines after line 44 (the comment "# Module 3a: add the get_my_expense_claims tool below this line.")

## Files Not Changing

- `mcp_runtime.py` - Already passes asker_id in metadata
- `tests/test_module3a.py` - Locked, provides the test suite
- `data/expense_claims.csv` - Given data
- `data/employees.csv` - Not needed for this module
- `handler.py` - Integration comes in module 3b
- `main.py` - No route changes needed

## Tests to Write

No new test files needed. The locked test file `tests/test_module3a.py` provides 7 tests:
1. Tool exists in server's tool list
2. Employee sees only their own claims
3. Claims sorted newest first
4. Each claim has all 8 fields
5. Tool input schema is empty
6. Call without asker fails with error
7. Unknown employee gets empty list

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3a.py` - Run the 7 unit tests
2. `uv run tools_check.py --as E017` - Manual verification for E017
3. `uv run tools_check.py --as E012` - Manual verification for E012
4. `uv run check.py` - Verify existing desk functionality still works

## What We Will Not Do

- **No new CSV files** - Use the existing synthetic data
- **No database** - Direct CSV reading is sufficient for this learning module
- **No caching** - Read the file fresh on each call
- **No pandas** - Use standard library `csv` module
- **No handler integration** - That's module 3b
- **No web interface testing** - The chat page can't use this tool until module 3b adds the agent
- **No additional security layers** - The metadata-based approach is the security model

## Implementation Strategy

This is a single unit of work: add one tool function following the existing `search_handbook` pattern. The implementation is straightforward:

1. Copy the pattern from `search_handbook` (Pydantic model, @mcp.tool decorator, context reading)
2. Replace the core logic (CSV reading and filtering instead of handbook search)
3. Test with the locked test suite
4. Verify with tools_check.py

Estimated complexity: Low. The pattern is established, the data format is simple, and the tests are complete.

