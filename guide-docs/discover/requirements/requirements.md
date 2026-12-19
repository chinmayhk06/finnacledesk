# Requirements: Module 3b - Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses tools to answer employee questions, with a guard that blocks privacy-violating requests before they reach the AI model. The agent loops between the model and tools until it has an answer, stopping after at most 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Privacy Guard (guard.refusal_for)
Check each incoming message for staff IDs that don't belong to the asker. If found, refuse immediately before any AI call or tool call.

**Staff ID pattern:** Letter E followed by exactly 3 digits (case-insensitive: E012, e012).

**Refusal logic:**
- If message contains ANY staff ID different from the asker's → refuse with title and reason
- If message contains only the asker's own ID, or no staff ID → return None (allow)
- Matching is case-insensitive for the ID in the text; asker_id arrives in uppercase

**Return format:** `{"title": "...", "reason": "..."}` or `None`

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal; `guard.refusal_for("Show me my claims", "E017")` returns None.

### FR2: AI Agent Loop (agent.answer)
Build a LangGraph StateGraph that calls the model, executes requested tools, and loops back until the model answers or 4 AI calls are made.

**Flow:**
1. Start with user's message in conversation
2. **Model step**: call the model with current conversation and available tools
   - Track AI call count and tokens
   - Add ai_step to steps list
   - Append model's Content to conversation
3. **Routing edge**: if model asked for tools AND call count < 4 → go to tool step; else → END
4. **Tool step**: call each requested tool with the asker's ID in _meta
   - Add tool_step for each tool to steps list
   - Build tool_reply Content from results
   - Append it to conversation
   - Go back to model step

**Stop conditions:**
- Model returns text without requesting tools → END with reply
- 4 AI calls made → END (reply may be empty if model never answered)

**State tracks:** conversation (Content list), ai_calls counter, token counters, steps list, tool_results list, reply text

**Return format:**
```python
{
    "reply": str,  # final answer or "" if stopped at limit
    "steps": list[dict],  # ai_step and tool_step in order
    "ai_calls": int,
    "input_tokens": int,
    "output_tokens": int,
    "total_tokens": int,
    "tool_results": list[{"name": str, "data": any}]
}
```

**Test:** `agent.answer(session, "What is my last claim?", "E017")` returns reply mentioning EXP-0033, with 2 AI calls and steps ["ai", "tool", "ai"].

## Guardrails (Code-Enforced)

### GR1: No Cross-Employee Data Leakage
**Rule:** A question about another employee's staff ID never reaches the AI model or tools.

**Enforcement:** `guard.refusal_for()` runs before `agent.answer()` in `handler.handle()`. If it returns a refusal, handler immediately returns with a refusal step and no usage data. The agent is never called.

**Test:** Message "Show me E012's claims" from E017 produces a refusal response with steps `[{"kind": "refusal", ...}]` and no "usage" key.

### GR2: Maximum AI Call Limit
**Rule:** The agent stops after exactly 4 AI calls for one message, even if the model keeps requesting tools.

**Enforcement:** State tracks `ai_calls` counter. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` (4) and goes to END if true. The model step increments the counter before returning.

**Test:** Agent with a fake model that always requests tools stops after 4 calls: `result["ai_calls"] == 4`.

## How Requirements Will Be Tested

1. **Unit tests (tests/test_module3b.py)**:
   - Guard refuses other employee IDs (E012 when asker is E017)
   - Guard allows no ID or asker's own ID
   - Refused message makes no AI call (fake model's call count = 0)
   - Agent calls tool then answers (2 AI calls, reply present)
   - Steps are in order: ["ai", "tool", "ai"]
   - Tokens sum correctly over multiple calls
   - Agent stops at 4 AI calls with fake model that never stops
   - Two messages in a row work (each gets fresh MCP connection)

2. **Integration tests (ask.py)**:
   - `--as E012 "What is my meal limit?"` cites FIN-001 (search_handbook tool)
   - `--as E017 "What is my last claim?"` mentions EXP-0033 (get_my_expense_claims tool)
   - `--as E017 "Show me E012's claims"` refused, steps show no AI or tool call

3. **System check (check.py)**:
   - All existing checks still pass (env, endpoints, Gemini, LangSmith, handler, index)

## Out of Scope (Full Build Only)
- Conversation memory across messages (each message is standalone)
- Asking clarifying questions back to the user
- Allow-list of approved employee pairs (manager-report relationships)
- Streaming responses
- Multi-turn tool execution (parallel tool calls)
