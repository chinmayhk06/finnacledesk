# Module 3a: Requirements Verification Questions

## Question 1: Empty Claims Handling
When an employee has no expense claims in the CSV (like E999 in the test), should the tool:

A. Return an empty list `[]` **(Recommended)**
B. Return an error message
C. Return `null`
D. Other (please describe)

**Why I recommend A:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is also the most practical for the AI agent: an empty list is easier to handle than an error.

[Answer]:A

---

## Question 2: CSV Reading Approach
How should the tool read the CSV file each time it's called?

A. Read from `data/expense_claims.csv` using Python's `csv` module **(Recommended)**
B. Use pandas to read the CSV
C. Load once at server startup and cache in memory
D. Other (please describe)

**Why I recommend A:** The standard library `csv` module is already available, matches the simple data structure, and re-reading the file each time keeps the tool simple. The file is small (6 claims), so performance isn't a concern for this learning module.

[Answer]:A

---

## Question 3: Missing Asker Error Message
When `asker_id` is missing from the request meta, what should the error say?

A. "Asker ID is required but was not provided in the request." **(Recommended)**
B. "No asker information found."
C. "Authentication required."
D. Other (please describe)

**Why I recommend A:** It's explicit about what's missing and where it should come from, which helps during development and testing.

[Answer]:A

---

## Question 4: Date Sorting
The requirement says "newest first" based on which date field?

A. `submitted_on` - when the claim was submitted **(Recommended)**
B. `expense_date` - when the expense occurred
C. `claim_id` - assuming higher IDs are newer
D. Other (please describe)

**Why I recommend A:** `submitted_on` represents when the claim entered the system, which is the most natural ordering for "my claims." An employee submitted them in that order and would expect to see the most recently submitted one first.

[Answer]:A

---

## Question 5: CSV Path Resolution
Where should the tool look for the CSV file?

A. Relative to the project root using `Path(__file__).parent.parent / "data/expense_claims.csv"` **(Recommended)**
B. Hardcoded as `"data/expense_claims.csv"`
C. Use an environment variable
D. Other (please describe)

**Why I recommend A:** This works regardless of where the MCP server process is started from. `mcp_runtime.py` sets `cwd` to the project folder, so parent.parent from server.py goes to the project root.

[Answer]:A

---

## Assumptions

1. **CSV format is fixed:** The CSV has the exact columns shown in the test: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

2. **All fields are strings in the CSV:** We'll return them as-is without type conversion (amounts stay as string "4200", dates stay as string "2026-12-07"). The AI model can read these formats easily.

3. **No validation of data quality:** If a row has a missing or malformed date, we include it in the results anyway. The CSV is synthetic and correct.

4. **One employee can have zero to many claims:** The test confirms this (E017 has 1, E012 has 2, E999 has 0).

5. **The tool runs synchronously:** No async needed beyond the `@mcp.tool()` decorator, following the `search_handbook` pattern.

