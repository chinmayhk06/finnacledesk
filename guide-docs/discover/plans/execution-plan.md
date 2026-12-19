# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py` (modify)
**Current state:** Contains empty `refusal_for()` function with NotImplementedError

**Changes:**
- Implement staff ID pattern matching using regex: `r'\bE\d{3}\b'` with case-insensitive flag
- Scan message text for all staff IDs
- Compare found IDs against asker_id (uppercase)
- Return `{"title": "...", "reason": "..."}` if any non-matching ID found
- Return `None` if no IDs found or only asker's ID found

**Why:** This enforces GR1 (no cross-employee data leakage) before the agent runs.

### 2. `agent.py` (modify)
**Current state:** Contains empty `answer()` function with NotImplementedError

**Changes:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import TypedDict for state schema
- Define state TypedDict with: conversation, ai_calls, input_tokens, output_tokens, total_tokens, steps, tool_results, reply, session, text, asker_id
- Implement `model_step()` node: calls `call_model()`, updates state with tokens and ai_step, appends Content to conversation
- Implement `tool_step()` node: calls `call_tool()` for each request, updates state with tool_step and tool_results, appends tool_reply to conversation
- Implement `should_continue()` edge: checks if tool_calls present AND ai_calls < MAX_AI_CALLS
- Build StateGraph: START → model_step → should_continue → {tool_step, END}, tool_step → model_step
- Compile and invoke graph with initial state
- Return result dict with reply, steps, ai_calls, tokens, tool_results

**Why:** This implements FR2 (AI agent loop) with GR2 (4 call limit) enforced in the routing edge.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refusing other employee IDs
- Guard allowing own ID or no ID
- Refused messages making no AI calls
- Agent calling tools then answering
- Steps in correct order
- Token summation
- Agent stopping at 4 calls
- Two messages through chat route

We will verify all tests pass after implementation.

## What We Will NOT Do

Following the module scope and checklist:
- ❌ Not adding conversation memory (each message is standalone)
- ❌ Not implementing clarifying questions back to user
- ❌ Not creating an allow-list for manager-report relationships
- ❌ Not changing any files except `guard.py` and `agent.py`
- ❌ Not modifying the locked test file `tests/test_module3b.py`
- ❌ Not changing `mcp_runtime.py`, `model_tools.py`, or `handler.py` (given files)

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py` (simpler, no dependencies)
2. Implement `agent.answer()` in `agent.py` (more complex, depends on understanding LangGraph)
3. Run unit tests: `uv run pytest tests/test_module3b.py`
4. Run integration tests with ask.py (3 scenarios from success criteria)
5. Run system check: `uv run check.py`
6. Fix any failures and re-test

**Rationale for order:** Guard is simpler and self-contained (just pattern matching). Agent is more complex with LangGraph setup, so we tackle it second. Testing comes after both implementations are complete.
