# Module 3b: Requirement Verification Questions

## 1. Staff ID Pattern Matching
When checking if a message mentions another employee's ID, should the guard match only the exact pattern E### (letter E followed by three digits), or should it also catch variations like "employee 012" or "staff 012"?

**Options:**
- A) Only match the exact pattern E### (case-insensitive), as shown in the examples (E012, e012)
- B) Also match variations like "employee ###" or "staff ###"
- C) Match any three-digit number that could be a staff ID
- D) Other (please describe)

**Recommended:** A — The examples show only E### format, and matching any three digits would create false positives.

[Answer]:A

## 2. Multiple Staff IDs in One Message
If a message mentions multiple staff IDs, some of which are the asker's own, should it be refused?
Example: "Compare my claims with E012's claims" (from E017)

**Options:**
- A) Refuse if ANY staff ID other than the asker's appears, even if the asker's ID is also present
- B) Allow if the asker's ID is present, regardless of other IDs
- C) Allow only if ALL IDs in the message are the asker's
- D) Other (please describe)

**Recommended:** A — The guardrail is about privacy; mentioning your own ID doesn't grant access to others'.

[Answer]:A

## 3. Agent Loop Return Values
After the agent finishes (either with an answer or hitting the 4-call limit), what should be returned if the model never gave a text answer?

**Options:**
- A) Return an empty string "" for the reply field
- B) Return a default message like "I couldn't complete the request"
- C) Return None for the reply field
- D) Other (please describe)

**Recommended:** A — The test expects `result.get("reply") or FINANCE_TEAM_REPLY` in handler.py, so "" lets that fallback work.

[Answer]:A

## 4. Tool Call Failure Handling
If a tool call fails (raises an exception), should the agent:

**Options:**
- A) Stop immediately and return the error
- B) Pass the error back to the model in tool_reply() so it can try a different approach
- C) Skip the failed tool and continue with other tools the model requested
- D) Other (please describe)

**Recommended:** B — `model_tools.py` already has `tool_step()` handling exceptions, and `tool_reply()` accepts errors.

[Answer]:B

## 5. State Structure
What fields should the LangGraph state TypedDict contain?

**Options:**
- A) Only: conversation (list of Contents), ai_calls (int), steps (list), tool_results (list), input_tokens, output_tokens, total_tokens
- B) Also include: session, asker_id, final_reply (str)
- C) Minimal: just conversation and ai_calls, compute everything else at the end
- D) Other (please describe)

**Recommended:** A — We need to track all metrics as we go, and session/asker_id can be passed separately to tool calls.

[Answer]:A

## 6. Routing Logic After Model Call
When should the agent route to END instead of continuing to the tool step?

**Options:**
- A) When ai_calls >= 4 OR when the model returns text without requesting tools
- B) Only when ai_calls >= 4
- C) Only when the model returns text without requesting tools
- D) Other (please describe)

**Recommended:** A — This enforces both the 4-call limit and normal completion when the model answers.

[Answer]:A

---

## Assumptions

1. **Asker ID format:** The asker_id parameter will always be in uppercase format (E###) as shown in employees.csv.

2. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml. The StateGraph API should be stable at this version.

3. **Tool listing:** The agent will call `list_tools(session)` once at the start to get available tools, then pass them to every `call_model()` call.

4. **Conversation structure:** The conversation starts with one user message, then alternates between model replies and tool results, as LangGraph and Gemini expect.

5. **Steps ordering:** Steps are appended in real-time order: an ai_step when call_model completes, then a tool_step for each tool call.

6. **Tool results structure:** Each tool result stored is `{"name": tool_name, "data": result_or_exception}` to match what handler.py's `_add_citations()` expects.
