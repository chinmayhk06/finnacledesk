# Module 3a: Code Generation Plan

## File: finnacle_mcp_server/server.py

### Step 1: Add imports
- [X] Import `csv` from Python standard library
- [X] Import `Path` from `pathlib`

**Why:** We need `csv` to read the expense_claims.csv file, and `Path` to construct a reliable file path that works regardless of where the process starts.

### Step 2: Create the input validation model
- [X] Add `GetMyExpenseClaimsInput` class that extends `BaseModel`
- [X] The class body should be `pass` (no fields)

**Why:** Following the pattern from `SearchHandbookInput`, we use a Pydantic model to validate inputs. An empty model enforces that the tool accepts no arguments - the model literally cannot pass an employee_id.

### Step 3: Implement the tool function
- [X] Add the `@mcp.tool()` decorator
- [X] Define function `get_my_expense_claims(ctx: Context) -> str`
- [X] Write the docstring describing what the tool returns, the format of each field, and that it takes no input

**Why:** The docstring is what the AI model sees when deciding whether to use this tool. It must be clear about dates being YYYY-MM-DD, amounts in rupees, and especially that there are no inputs.

### Step 4: Read the asker from metadata
- [X] Call `asker_id_from(ctx)` to get who is asking
- [X] Check if `asker is None`
- [X] If None, raise `ValueError("Asker ID is required but was not provided in the request.")`
- [X] Log to stderr with `logger.info("get_my_expense_claims called by %s", asker)`

**Why:** This is the security boundary. If there's no asker in the metadata, we must fail immediately and clearly. Logging helps with debugging but goes to stderr so it doesn't break the MCP protocol (which uses stdout).

### Step 5: Read and parse the CSV file
- [X] Construct file path: `claims_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [X] Open the file with `open(claims_path, "r", encoding="utf-8")`
- [X] Create a `csv.DictReader` to read rows as dictionaries
- [X] Convert to a list: `all_claims = list(reader)`

**Why:** `Path(__file__).parent.parent` goes from server.py up to finnacle_mcp_server/ then to the project root, where data/ lives. DictReader automatically uses the CSV header to create dictionaries with keys like "claim_id", "employee_id", etc.

### Step 6: Filter claims for the asker
- [X] Filter: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker]`

**Why:** This is where we enforce that an employee only sees their own claims. We match the asker_id from metadata against the employee_id column.

### Step 7: Sort by submission date, newest first
- [X] Sort: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why:** The requirement says "newest first" based on submitted_on. `reverse=True` gives us descending order. Since dates are in YYYY-MM-DD format, lexical sorting works correctly.

### Step 8: Return as JSON
- [X] Return `json.dumps(my_claims, ensure_ascii=False)`

**Why:** Following the `search_handbook` pattern exactly. `ensure_ascii=False` allows proper encoding of any Unicode characters. The result is a JSON string that the MCP protocol sends back to the desk.

---

## Verification Steps (after code is written)

### Step 9: Run unit tests
- [X] Execute `uv run pytest tests/test_module3a.py`
- [X] Verify all 7 tests pass

### Step 10: Manual verification with tools_check.py
- [X] Run `uv run tools_check.py --as E017`
- [X] Verify output shows only EXP-0033
- [X] Run `uv run tools_check.py --as E012`
- [X] Verify output shows EXP-0031 and EXP-0027 in that order

### Step 11: Run full system check
- [X] Execute `uv run check.py`
- [X] Verify all checks pass (confirms we didn't break existing functionality)

---

**Total steps: 11** (8 implementation + 3 verification)

