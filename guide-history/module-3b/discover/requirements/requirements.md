# Module 3b: Requirements

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that limits AI model calls to 4 per message to prevent runaway loops.

## Functional Requirements

### FR1: Guard Refuses Other Employees' IDs
The guard checks every message for staff IDs (pattern E### like E012 or e012, case-insensitive). If the message contains any staff ID other than the asker's own ID, refuse it with a title and reason. If the message mentions no staff IDs, or only the asker's own ID, return None to allow it through.

**How tested:** Unit tests in `test_module3b.py` check that "Show me E012's claims" from E017 is refused, while "Show me E017's claims" or "What is my last claim?" from E017 are allowed. The refusal test confirms that model.calls == 0, proving no AI call happened.

### FR2: Agent Loop with LangGraph
The agent runs a LangGraph StateGraph with three parts:
- **Model step:** Calls the AI model with the conversation and available tools; increments ai_calls counter; appends an ai_step to steps.
- **Tool step:** Calls each tool the model requested; appends a tool_step for each; adds tool results to conversation via tool_reply().
- **Routing edge:** After the model step, goes to END if ai_calls >= 4 or if the model gave a text answer without requesting tools; otherwise goes to the tool step. After the tool step, always goes back to the model step.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that ai_calls == 2 (model asks for tool, then answers), and the tool result contains EXP-0033. `test_the_agent_stops_after_four_ai_calls` gives a fake model that never stops asking for tools, and confirms model.calls <= 4.

### FR3: Steps in Order
The returned steps list shows what happened in time order: each AI call (kind "ai"), then each tool call (kind "tool" or "search"), then the next AI call, and so on.

**How tested:** `test_the_steps_are_in_the_order_they_happened` checks that the kinds list is ["ai", "tool", "ai"] for a one-tool-call conversation.

### FR4: Usage Metrics Accumulation
The agent returns ai_calls, input_tokens, output_tokens, and total_tokens, summed over all AI calls in the conversation.

**How tested:** `test_the_tokens_are_added_up` checks that two AI calls with 100 input + 20 output each give (200, 40, 240) in the final result.

### FR5: Tool Results for Citations
The agent returns tool_results, a list where each entry has "name" (the tool name) and "data" (what the tool returned, or an exception if it failed). This lets handler.py's `_add_citations()` find handbook search results.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that tool_results contains an entry with name "get_my_expense_claims" and data showing claim EXP-0033.

## Guardrails (Enforced in Code)

### G1: No AI Call for Refused Messages
A message that names another employee's staff ID must be refused by the guard before `agent.answer()` is called, so nothing about that question ever reaches the AI model. This is enforced by handler.py calling `guard.refusal_for()` first.

**How enforced:** The guard uses a regular expression `r"\bE\d{3}\b"` (case-insensitive) to find all staff IDs in the text. If any ID found does not match the asker_id (after upper-casing), return a refusal dict. Otherwise return None. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` proves model.calls == 0.

### G2: Maximum 4 AI Calls per Message
The agent must stop after 4 AI calls, even if the model keeps requesting tools. This prevents a confused model from looping forever and wasting money.

**How enforced:** The state tracks ai_calls (integer, starts at 0). The model step increments it by 1 each time. The routing edge checks `ai_calls >= MAX_AI_CALLS` (where MAX_AI_CALLS = 4) and routes to END if true, skipping the tool step. The test with tool_turns=100 confirms the agent stops at 4.

## What We Will Not Do
- Conversation memory across messages (the full build has this)
- Asking clarifying questions back to the user
- A YAML allow-list of safe staff IDs
- Handling image messages (already refused in handler.py)
