# Code Generation Plan: Module 3b

## Part 1: Implement guard.py

### Step 1.1: Import regex module
- [x] Add `import re` at the top of guard.py

### Step 1.2: Define staff ID pattern and implement refusal_for()
- [x] Create regex pattern: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] Find all staff IDs in the message text using `re.findall()`
- [x] Convert found IDs to uppercase for comparison
- [x] Check if any found ID differs from asker_id
- [x] Return `{"title": "...", "reason": "..."}` if mismatch found (friendly tone)
- [x] Return `None` if no IDs found or only asker's ID present

### Step 1.3: Test guard function locally
- [x] Verify `refusal_for("Show me E012's claims", "E017")` returns refusal
- [x] Verify `refusal_for("Show me e012's claims", "E017")` returns refusal (case-insensitive)
- [x] Verify `refusal_for("What is my limit?", "E017")` returns None
- [x] Verify `refusal_for("Show me E017's claims", "E017")` returns None (own ID)

## Part 2: Implement agent.py

### Step 2.1: Import dependencies
- [x] Add `from typing import TypedDict`
- [x] Add `from langgraph.graph import StateGraph, END`
- [x] Import helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `from google.genai import types` for Content objects
- [x] Import `import time` for timing tool calls

### Step 2.2: Define State TypedDict
- [x] Create `AgentState` with fields:
  - `conversation`: list (Content objects)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list (of step dicts)
  - `tool_results`: list (of tool result dicts)
  - `reply`: str
  - `session`: ClientSession
  - `asker_id`: str

### Step 2.3: Implement model_step() node
- [x] Extract session, conversation from state
- [x] Get available tools with `await list_tools(session)`
- [x] Call `await call_model(conversation, tools)`
- [x] Increment `ai_calls` counter
- [x] Add `ai_step()` to `steps` list
- [x] Update token counters (add result's tokens to state's tokens)
- [x] Append result's Content to conversation
- [x] Extract reply text if present
- [x] Store tool_calls in state for routing edge
- [x] Return updated state dict

### Step 2.4: Implement tool_step() node
- [x] Extract session, tool_calls, asker_id from state
- [x] For each tool call:
  - Record start time
  - Call `await call_tool(session, call.name, call.args, asker_id)`
  - Calculate elapsed time
  - Add `tool_step()` to steps list
  - Add `{"name": call.name, "data": result}` to tool_results list
  - Build (call, result) tuple for tool_reply
- [x] Create tool reply Content with `tool_reply(calls_and_results)`
- [x] Append tool reply to conversation
- [x] Clear tool_calls from state (done processing)
- [x] Return updated state dict

### Step 2.5: Implement should_continue() routing edge
- [x] Check if `state.get("tool_calls")` has items
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS` (4)
- [x] Return `"tool_step"` if both true, else `END`
- [x] Note: This is an edge function, it only returns the next node name, doesn't modify state

### Step 2.6: Build and compile StateGraph
- [x] Create `StateGraph(AgentState)`
- [x] Add node: `graph.add_node("model_step", model_step)`
- [x] Add node: `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})`
- [x] Add edge: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

### Step 2.7: Implement answer() function wrapper
- [x] Create initial state with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - ai_calls: 0
  - All token counters: 0
  - steps: []
  - tool_results: []
  - reply: ""
  - session: session
  - asker_id: asker_id
- [x] Invoke graph: `result = await app.ainvoke(initial_state)`
- [x] Extract and return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Part 3: Testing

### Step 3.1: Run unit tests
- [x] Execute `uv run pytest tests/test_module3b.py`
- [x] Verify all tests pass
- [x] If failures, debug and fix issues

### Step 3.2: Run integration tests with ask.py
- [x] Test: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify output cites FIN-001
- [x] Test: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify output mentions EXP-0033 only
- [x] Test: `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal response with no AI call and no tool call in steps

### Step 3.3: Run system check
- [x] Execute `uv run check.py`
- [x] Verify all checks pass

### Step 3.4: Write test report
- [x] Document test results with real output quotes
- [x] Note any issues found and how they were resolved
