"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # List of types.Content objects
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list  # List of step dicts (ai_step, tool_step)
    tool_results: list  # List of {"name": str, "data": any}
    reply: str
    session: ClientSession
    asker_id: str
    tool_calls: list  # Temporary: current tool calls to process


async def model_step(state: AgentState) -> dict:
    """Call the model with current conversation and available tools."""
    session = state["session"]
    conversation = state["conversation"]
    
    # Get available tools from MCP server
    tools = await list_tools(session)
    
    # Call the model
    result = await call_model(conversation, tools)
    
    # Update state
    return {
        "ai_calls": state["ai_calls"] + 1,
        "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
        "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
        "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
        "steps": state["steps"] + [ai_step(state["ai_calls"] + 1, result)],
        "conversation": state["conversation"] + [result["content"]],
        "reply": result["text"] if result["text"] else state["reply"],
        "tool_calls": result["tool_calls"],
    }


async def tool_step(state: AgentState) -> dict:
    """Execute all requested tool calls."""
    session = state["session"]
    tool_calls = state["tool_calls"]
    asker_id = state["asker_id"]
    
    calls_and_results = []
    new_steps = []
    new_tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, dict(call.args), asker_id)
            elapsed = time.time() - start
            new_steps.append(make_tool_step(call.name, result, elapsed))
            new_tool_results.append({"name": call.name, "data": result})
            calls_and_results.append((call, result))
        except Exception as e:
            elapsed = time.time() - start
            new_steps.append(make_tool_step(call.name, e, elapsed))
            calls_and_results.append((call, e))
    
    # Create tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    
    # Update state
    return {
        "steps": state["steps"] + new_steps,
        "tool_results": state["tool_results"] + new_tool_results,
        "conversation": state["conversation"] + [tool_reply_content],
        "tool_calls": [],  # Clear after processing
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to continue with tools or end."""
    # Check if model requested tools AND we haven't hit the limit
    if state.get("tool_calls") and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add edges
    graph.add_conditional_edges(
        "model_step",
        should_continue,
        {
            "tool_step": "tool_step",
            END: END,
        }
    )
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tool_calls": [],
    }
    
    # Run the graph
    result = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": result["reply"],
        "steps": result["steps"],
        "ai_calls": result["ai_calls"],
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "total_tokens": result["total_tokens"],
        "tool_results": result["tool_results"],
    }
