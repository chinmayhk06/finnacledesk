# Execution Plan - Module 1: Gemini API Call

## Overview
This module adds one piece of functionality: the body of `call_gemini()` in `gemini_client.py`. All other files remain unchanged. The implementation will use tenacity for retry logic and measure total elapsed time including retries.

## Files to Change

### 1. `gemini_client.py` - Add implementation to call_gemini()
**Current state:** The function raises `NotImplementedError("Module 1: fill in call_gemini()")`

**Changes:**
- Replace the NotImplementedError with working code
- Create an inner function `_make_call()` that does the actual API call
- Decorate the inner function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- Wrap the call in timing logic to measure total duration
- Parse the response to extract `.text` and `.usage_metadata` fields
- Return a dict with `reply`, `usage_metadata` (renamed fields), and `duration`
- If all retries fail, catch the exception and raise `GeminiAPIError` with a short message

**Rationale:** Using an inner function allows the @retry decorator to handle the retry logic while the outer function measures total elapsed time including waits between retries.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - checks reply field
- `test_it_returns_the_real_token_counts` - checks usage_metadata with correct field names
- `test_it_sends_the_question_and_the_instruction` - checks parameters passed to Gemini
- `test_it_reports_how_long_the_call_took` - checks duration field
- `test_a_failure_is_retried` - checks retry happens
- `test_it_gives_up_after_three_attempts` - checks 3 attempts max
- `test_live_gemini_answers` - optional live test with real API

## What We Will Not Do

**Not in scope for Module 1:**
- Conversation history (Module 3)
- Image handling (later module)
- Caching responses
- Custom retry strategies per error type
- Detailed logging of retry attempts
- Validation of API key format
- Response streaming
- Timeout configuration beyond tenacity's defaults

**Files we will not change:**
- `handler.py` - already handles GeminiAPIError correctly
- `main.py`, `ask.py`, `check.py` - already work with the expected return format
- `ui/` - frontend already displays token counts
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies are correct
- `.env` - configuration is separate from code

## Implementation Order

1. **Write the code** in `gemini_client.py`
   - Define inner function `_make_call()` with the API call logic
   - Add @retry decorator to inner function
   - Implement outer function with timing and error handling
   
2. **Run unit tests** to verify logic with fake Gemini client
   - `uv run pytest tests/test_module1.py`
   
3. **Run integration tests** with real API
   - `uv run ask.py "What is FinnacleDesk?" --as E012`
   - `uv run check.py`
   
4. **Verify all success criteria** before marking complete

## Risk Mitigation

**Risk:** Timing measurement might not include retry waits
**Mitigation:** Use `time.time()` before and after calling the inner function that has @retry decorator

**Risk:** Response object might not have expected attributes
**Mitigation:** The tests use a fake client that matches the real API structure, giving us confidence in the implementation

**Risk:** API key might be missing
**Mitigation:** Let it fail naturally - `os.getenv()` returns None, and genai.Client will raise an error, which is correct behavior (fail fast)

## Success Criteria Mapping

| Requirement | Test Method | Expected Result |
|------------|-------------|-----------------|
| FR1: Call Gemini correctly | test_it_sends_the_question_and_the_instruction | Parameters match MODEL_NAME, contents, system_instruction |
| FR2: Return real tokens | test_it_returns_the_real_token_counts | usage_metadata matches response values exactly |
| FR3: Retry with backoff | test_a_failure_is_retried, test_it_gives_up_after_three_attempts | 1 failure → 2 calls; 5 failures → 3 calls then GeminiAPIError |
| FR4: Track total duration | test_it_reports_how_long_the_call_took | duration is a number >= 0 |
| G1: Key security | Manual check at Finish | grep finds no keys in staged files |
| G2: Preserve structure | Checklist verification | Only gemini_client.py changes |
| G3: Accurate tokens | test_it_returns_the_real_token_counts | Direct copy from response, no calculation |
