# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py` (modify)
Fill in the `refusal_for(text, asker_id)` function:
- Use a regular expression to find all staff IDs matching pattern E### (case-insensitive)
- Compare each found ID (uppercased) against the asker_id
- If any ID doesn't match, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py` (modify)
Fill in the `answer(session, text, asker_id)` function:
- Define a TypedDict for the LangGraph state with fields: conversation, ai_calls, steps, tool_results, input_tokens, output_tokens, total_tokens, final_reply
- Create three functions: `model_step(state)`, `tool_step(state)`, and `should_continue(state)`
- Build a StateGraph with the two steps and conditional routing
- Run the graph and return the final state as a dict

The model_step will:
- Call `list_tools(session)` to get available tools
- Call `call_model(state["conversation"], tools)` with the conversation so far
- Increment ai_calls
- Add the model's Content to the conversation
- Append an ai_step to steps
- Accumulate tokens
- Store the text reply in final_reply

The tool_step will:
- For each tool call from the last model reply, call `call_tool(session, name, args, asker_id)`
- Collect results (or exceptions) and append a tool_step for each
- Add tool results to tool_results list
- Build a tool_reply Content and append it to conversation

The should_continue routing function will:
- Return END if ai_calls >= 4
- Return END if the last model reply has no tool_calls
- Otherwise return "tools" to route to tool_step

## Tests to Write
No new test files needed. The module's tests are already in `tests/test_module3b.py` (locked).

## Tests to Run
1. `uv run pytest tests/test_module3b.py` — all 8 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` — should be refused with no AI or tool call
5. `uv run check.py` — all checks must pass

## What We Will Not Do
- Change any of the given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`)
- Add conversation memory or multi-turn dialogue
- Build a YAML allow-list for staff IDs
- Handle questions back to the user
