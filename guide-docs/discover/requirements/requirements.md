# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to reliably call Google's Gemini API and return the response with accurate token usage data for cost tracking.

## Functional Requirements

### FR1: Call Gemini API with proper configuration
The function must call Gemini using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to authenticate
- `client.models.generate_content()` with:
  - `model=MODEL_NAME` ("gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and system_instruction are passed correctly.

### FR2: Return response with real token counts
The function must return a dictionary with:
- `reply`: the text from `response.text` (empty string if none)
- `usage_metadata`: dictionary with `input_tokens`, `output_tokens`, `total_tokens` read from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count`
- `duration`: total seconds the call took (float or int), including any retries

**Test:** `test_it_returns_the_real_token_counts` checks the usage_metadata has the exact values from the response. `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry failed calls with exponential backoff
When a call fails (any exception), retry it automatically:
- Maximum 3 attempts total
- Wait between retries using exponential backoff: 1s, 2s, 4s (tenacity's `wait_exponential(multiplier=1, min=1, max=4)`)
- If all 3 attempts fail, raise `GeminiAPIError` with a short message

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` checks exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Track total duration including retries
The `duration` field must include all retry attempts and wait times between them, giving the complete user-facing latency.

**Test:** Verified by `test_it_reports_how_long_the_call_took` - the duration must be >= 0 and represent actual elapsed time.

## Guardrails

### G1: API key security
The API key is read from the environment using `os.getenv("GEMINI_API_KEY")`. It must never be printed to console, written to files, or logged.

**Enforcement:** The key is only passed to `genai.Client()` constructor and never stored in variables that might be logged or printed.

**Test:** Manual check at Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: Preserve existing structure
The function must not modify:
- The `@traceable` decorator (LangSmith depends on it)
- The imports, MODEL_NAME, or GeminiAPIError class
- Any other files: handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py
- The library versions in pyproject.toml

**Enforcement:** Code changes are limited to the body of `call_gemini()` only.

**Test:** `test_module1.py` runs with the existing test infrastructure. The execution plan checklist confirms no other files change.

### G3: Accurate token reporting
Token counts must come from `response.usage_metadata` fields, never estimated or invented. LangSmith's cost calculations depend on these being accurate.

**Enforcement:** The usage_metadata dictionary is populated directly from the response object's fields with no calculations or hardcoded values.

**Test:** `test_it_returns_the_real_token_counts` asserts the returned counts match the fake response's values exactly, with an error message: "Read the counts from the response's usage_metadata; never make them up."

## Testing Strategy

**Unit tests:** `tests/test_module1.py` uses a fake Gemini client (FakeClient) to test without an API key:
- Response parsing and return value structure
- Retry behavior on failures
- Request parameter passing
- Duration tracking

**Integration test:** The `@pytest.mark.live` test calls real Gemini (skipped by default, runs only with RUN_LIVE=1).

**End-to-end tests:**
- `uv run ask.py "What is FinnacleDesk?" --as E012` - CLI tool that calls handler → call_gemini → real Gemini
- `uv run check.py` - runs all system checks including a real Gemini call

**Success criteria:** All tests pass, ask.py prints a reply with token counts > 0, and check.py shows all PASS.
