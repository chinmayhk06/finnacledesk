# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs, should we match only the exact pattern `E` followed by 3 digits (E012), or should we also catch variations like:
- More than 3 digits (E0123, E12345)?
- Other prefixes (EMP012, EMPL012)?

**Options:**
A. Only match E followed by exactly 3 digits (E012, e012)
B. Match E followed by 3 or more digits (E012, E0123, e0123)
C. Match any variation with numbers after E
D. Other (please describe)

**Recommended:** A
**Reason:** The task explicitly mentions "E012 or e012" as examples, and test cases use 3-digit IDs only. Matching the exact pattern keeps it simple and avoids false positives.

[Answer]:A

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E017's"), should we:
- Refuse if ANY ID is not the asker's?
- Allow if at least one ID matches the asker's?
- Check only the first ID found?

**Options:**
A. Refuse if ANY staff ID mentioned is different from the asker's
B. Allow if at least one ID is the asker's
C. Check only the first ID found
D. Other (please describe)

**Recommended:** A
**Reason:** The safety requirement says "a question about another employee's claims is refused", so any mention of another ID should trigger refusal.

[Answer]:A

---

## Question 3: LangGraph state structure
For the agent's StateGraph, what should the state TypedDict contain? Should it track:
- Just the conversation (messages)?
- Conversation plus counters (ai_calls, tokens)?
- Conversation, counters, and accumulated results (steps, tool_results)?

**Options:**
A. Only messages (list of Content objects)
B. Messages plus ai_calls counter
C. Messages, counters (ai_calls, tokens), and accumulated results (steps, tool_results, reply)
D. Other (please describe)

**Recommended:** C
**Reason:** The function must return ai_calls, tokens, steps, tool_results, and reply. Tracking them in state makes it easy to accumulate across the loop and return at the end.

[Answer]:C

---

## Question 4: When to end the agent loop
The agent should stop after the model's final answer OR after 4 AI calls. If the model keeps asking for tools and we hit 4 calls, should we:
- Stop immediately (the reply stays empty)?
- Make one more call without tools to get a final answer (5 total calls)?
- Return whatever we have (might be incomplete)?

**Options:**
A. Stop at 4 AI calls, reply stays empty if the model didn't answer yet
B. Make one more call without tools to force an answer (5 AI calls total)
C. After 4 AI calls, return a default message like "I couldn't complete this"
D. Other (please describe)

**Recommended:** A
**Reason:** The rule says "stops after 4 AI calls", and the test checks `result["ai_calls"] <= 4`. The requirement is a hard limit to prevent cost overruns.

[Answer]:A

---

## Question 5: Tool call error handling
If a tool call fails (e.g., the MCP server is down, or the tool returns an error), should the agent:
- Stop the loop and return an error?
- Record the error as a step and let the model try again?
- Skip the tool and continue?

**Options:**
A. Stop the loop and return an error response
B. Pass the error back to the model in tool_reply() and let it try again or answer
C. Skip failed tools silently
D. Other (please describe)

**Recommended:** B
**Reason:** `model_tools.py` already has `tool_step()` handling errors, and `tool_reply()` accepts exceptions. Letting the model see the error gives it a chance to answer or try a different tool.

[Answer]:B

---

## Question 6: Refusal message wording
For the guard's refusal when someone asks about another employee's ID, what tone should the title and reason have?

**Options:**
A. Formal and direct: "Access denied" / "You cannot view other employees' information"
B. Friendly and explanatory: "Can't show that" / "I can only show your own expense claims, not other employees'"
C. Brief and neutral: "Not allowed" / "Questions about other staff IDs are not permitted"
D. Other (please describe)

**Recommended:** B
**Reason:** FinnacleDesk is a help desk for employees, so a friendly tone fits better than formal security language. The user should understand why, not just that they can't.

[Answer]:B

---

## Assumptions

1. **Asker ID format**: The asker_id passed to both functions is always in uppercase (E012, E017) based on the test cases and employees.csv structure.

2. **Case-insensitive matching**: When scanning the message text, we'll match staff IDs case-insensitively (E012, e012, E012) since the task mentions "e012" as a variant.

3. **No partial matches**: We won't refuse messages that contain "E0" or "E" alone, only complete staff ID patterns like E012.

4. **LangGraph version**: We'll use langgraph 1.2.16 as pinned in pyproject.toml and implement the graph with StateGraph, nodes for model and tool steps, and conditional edges for routing.

5. **Conversation structure**: The agent starts with a single user message and builds a conversation list (Gemini's Content objects) that includes the user message, model responses, and tool results, all passed to call_model() on each AI call.

6. **Step ordering**: Steps are added to the state in the order they happen: ai_step after each call_model, tool_step after each call_tool, ensuring they appear in chronological order in the final result.
