# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regular expression matching
- [x] Define regex pattern `r"\bE\d{3}\b"` with `re.IGNORECASE` flag to find staff IDs
- [x] Find all staff IDs in the text using `re.findall()`
- [x] For each found ID, compare it (uppercased) with the asker_id
- [x] If any ID doesn't match the asker, return `{"title": "Access denied", "reason": "You can only view your own information."}`
- [x] If no mismatches found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state definition
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `ClientSession` from `mcp` (already imported)
- [x] Import functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `types` from `google.genai` for Content objects

## Step 3: Define the State TypedDict
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation: list[types.Content]` — the growing conversation
  - `ai_calls: int` — count of AI calls so far
  - `steps: list[dict]` — the "What I did" steps
  - `tool_results: list[dict]` — collected tool results for handler.py
  - `input_tokens: int` — sum of input tokens
  - `output_tokens: int` — sum of output tokens
  - `total_tokens: int` — sum of total tokens
  - `final_reply: str` — the model's last text answer

## Step 4: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get the session and asker_id (need to pass these via closure or use a factory function)
- [x] Call `tools = await list_tools(session)` once per message (cache in closure)
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
- [x] Store text: `state["final_reply"] = result["text"]`
- [x] Return the modified state

## Step 5: Implement tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last model reply from `state["conversation"][-1]`
- [x] Extract tool_calls from that reply's parts
- [x] For each tool call:
  - Start timing with `start = time.time()`
  - Try calling `result = await call_tool(session, call.name, call.args, asker_id)`
  - If exception, capture it as result
  - Append `tool_step(call.name, result, time.time() - start)` to `state["steps"]`
  - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Build tool reply: `calls_and_results = [(call, result) for call, result in zip(tool_calls, results)]`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return the modified state

## Step 6: Implement should_continue routing function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last model reply from `state["conversation"][-1]`
- [x] Check if it has any function_call parts
- [x] If no tool calls found, return `END`
- [x] Otherwise return `"tools"`

## Step 7: Build the StateGraph
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 8: Implement the answer() function wrapper
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Get tools list once: `tools = await list_tools(session)`
- [x] Create nested functions for model_step and tool_step that close over session, asker_id, and tools
- [x] Initialize state: `initial_state = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "ai_calls": 0, "steps": [], "tool_results": [], "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "final_reply": ""}`
- [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with: `reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results`

## Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and check all 8 tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 appears
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass

## Step 10: Fix any issues
- [x] If tests fail, debug and fix
- [x] Re-run all tests to confirm
