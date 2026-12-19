# Module 3a Requirements: get_my_expense_claims Tool

## Goal

Add `get_my_expense_claims` as the first MCP tool that accesses private employee data. The tool returns an employee's own expense claims as JSON, newest first. This establishes the security pattern: who is asking comes from the system (the desk's request metadata), never from the AI model.

## Functional Requirements

### FR1: Return Only the Asker's Claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker, as a JSON list of objects. Each claim object contains all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` calls the tool as E017 and verifies the result contains only claim EXP-0033 (E017's one claim). `test_claims_come_newest_first` calls as E012 and verifies both returned claims have `employee_id` "E012".

### FR2: Sort by Submission Date, Newest First
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `test_claims_come_newest_first` calls as E012 and verifies the claim_ids are `["EXP-0031", "EXP-0027"]` in that order. EXP-0031 was submitted on 2026-12-02, EXP-0027 on 2026-11-21, so newest (0031) comes first.

### FR3: Return All Required Fields
Each claim includes every field from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain as strings in YYYY-MM-DD format; amounts remain as strings representing rupees.

**Test:** `test_each_claim_has_the_described_fields` calls the tool and checks that all 8 fields exist. It verifies `expense_date` is formatted as "2026-12-07".

### FR4: Accept No Input
The tool's input schema has no properties. The model cannot pass any argument, including an employee ID. This prevents the model from attempting to request another employee's claims.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's schema from the MCP server and asserts `schema.get("properties")` is empty.

### FR5: Return Empty List for Unknown Employee
If the asker's ID does not appear in the CSV, return an empty list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 (not in the CSV) and verifies the result is `[]`.

### FR6: Tool Exists and is Callable
The tool is registered with the MCP server as `get_my_expense_claims` and can be listed and called.

**Test:** `test_the_tool_exists` lists all tools from the server and verifies `"get_my_expense_claims"` is in the list.

## Guardrails (Security Requirements)

### GR1: Asker ID Comes from Request Metadata Only
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. This is set by `mcp_runtime.py` based on the authenticated session, never by the AI model.

**How enforced:** The tool's Pydantic input model accepts zero fields. The only way the tool knows who is asking is from the context object, which the desk controls.

**Test:** `test_the_tool_takes_no_inputs` verifies the input schema is empty.

### GR2: Call with No Asker Fails Clearly
If `asker_id` is `None` (missing from metadata), the tool raises an error immediately with the message "Asker ID is required but was not provided in the request." This prevents accidental calls that could leak data.

**How enforced:** The tool checks `if asker is None` and raises `ValueError` with the specified message before reading the CSV.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting `meta` and verifies `result.isError` is `True` and the error message contains "asker".

### GR3: No Employee Sees Another's Claims
Because the tool filters by `asker_id` from metadata and has no input, an employee can only retrieve their own claims. The model cannot craft a prompt or argument to bypass this.

**How enforced:** Combination of GR1 (asker from metadata) and FR1 (filter by asker_id).

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both verify that returned claims match only the asker's ID.

## Non-Requirements

- **No type conversion:** Dates and amounts stay as strings from the CSV.
- **No CSV validation:** Assume the CSV is well-formed.
- **No caching:** Read the file on every call.
- **No async file I/O:** Use standard library `csv` module synchronously.
- **No integration with handler.py:** This tool is for the agent in module 3b; until then it's tested only via `tools_check.py` and pytest.

## Success Verification

The module is complete when:

1. `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. `uv run tools_check.py --as E017` - prints claims for E017, shows EXP-0033 only
3. `uv run tools_check.py --as E012` - prints claims for E012, shows EXP-0031 and EXP-0027 only
4. `uv run check.py` - all checks pass (this validates the existing desk still works)

