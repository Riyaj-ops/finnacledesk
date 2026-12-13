"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the LangGraph nodes."""
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    final_reply: str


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
    # Get available tools once at the start
    tools = await list_tools(session)
    
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model with the current conversation."""
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Update state
        state["ai_calls"] += 1
        state["conversation"].append(result["content"])
        state["steps"].append(ai_step(state["ai_calls"], result))
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        state["final_reply"] = result["text"]
        
        return state
    
    async def tools_step(state: AgentState) -> AgentState:
        """Call the tools the model requested."""
        # Get the last model reply
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the model's reply
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
            except Exception as e:
                result = e
            
            elapsed = time.time() - start
            state["steps"].append(tool_step(call.name, result, elapsed))
            state["tool_results"].append({"name": call.name, "data": result})
            calls_and_results.append((call, result))
        
        # Add tool results to the conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def should_continue(state: AgentState) -> str:
        """Route to tools if the model requested them and we haven't hit the limit, else END."""
        # Stop if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last model reply has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Initialize state and run
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "final_reply": "",
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["final_reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
