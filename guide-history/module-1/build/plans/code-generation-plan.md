# Code Generation Plan - Module 1: Gemini API Call

## File: gemini_client.py

### Step 1: Define the inner function with retry decorator
- [x] Create inner function `_make_call()` that accepts no parameters (uses closure to access message_text and system_instruction)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator to the inner function
- [x] Inside `_make_call()`: create the Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from `_make_call()`

**Rationale:** The inner function handles the actual API call. The @retry decorator automatically retries on any exception, waiting with exponential backoff between attempts.

### Step 2: Implement the outer function with timing and error handling
- [x] Remove the `raise NotImplementedError(...)` line
- [x] Record start time using `start_time = time.time()`
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] In the try block: call `response = _make_call()` to get the response (tenacity handles retries)
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Extract the reply: `reply = response.text` (use empty string if response.text doesn't exist)
- [x] Extract usage metadata from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build and return the result dictionary with keys: `reply`, `usage_metadata` (dict with input_tokens, output_tokens, total_tokens), `duration`

**Rationale:** Measuring time around the `_make_call()` captures the total duration including all retry attempts and waits. This gives accurate user-facing latency.

### Step 3: Handle retry exhaustion
- [x] In the except block: catch `Exception` (tenacity's RetryError or any exception after 3 attempts)
- [x] Log the error using `logger.error(f"Gemini API failed after retries: {e}")`
- [x] Raise `GeminiAPIError("Gemini API failed after retries")`

**Rationale:** When tenacity exhausts all 3 attempts, it raises a RetryError wrapping the original exception. We catch it, log for debugging, and raise our custom GeminiAPIError that handler.py knows how to handle.

### Step 4: Handle empty response text safely
- [x] Use `getattr(response, 'text', '')` or a try-except to handle cases where response.text might not exist
- [x] This ensures we return an empty string rather than causing an AttributeError

**Rationale:** The docstring specifies returning `""` if there is no text. Using getattr with a default or a try-except makes the code defensive against unexpected response structures.

## Verification Steps

### After writing code:
- [x] Run `uv run pytest tests/test_module1.py` - all tests should pass (live test skipped)
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print a reply with token counts > 0
- [x] Run `uv run check.py` - all checks should PASS

## Implementation Notes

**Why an inner function?**
The @retry decorator needs to wrap the actual API call so it can retry it. If we put @retry on the outer `call_gemini()` function, we couldn't measure the total duration correctly (we'd be inside the retried function). By using an inner function, we measure time outside the retry loop while tenacity handles the retry logic inside.

**Why catch all exceptions?**
The requirement (FR3) says retry on any failure for maximum reliability. The tests use RuntimeError to simulate failures, but in production we might see network errors, API errors, etc. Catching all exceptions ensures the help desk stays reliable.

**Token count field mapping:**
- Gemini's response has: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- Our return dict needs: `input_tokens`, `output_tokens`, `total_tokens`
- The @traceable decorator and LangSmith expect these standard names in usage_metadata

**Duration precision:**
Using `time.time()` gives us float seconds with microsecond precision, which is plenty accurate for tracking API call times that are typically hundreds of milliseconds to seconds.
