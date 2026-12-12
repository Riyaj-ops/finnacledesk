# Requirements - Module 1: Gemini Client Implementation

## Goal

Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini AI and return the response with accurate token counts. This function is the bridge between FinnacleDesk and the AI model - it must handle temporary failures gracefully and provide real usage data for cost tracking.

## Functional Requirements

### FR1: Send question and system instruction to Gemini
The function creates a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined in the file)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini its role)

**Test:** Call `call_gemini("What is my meal limit?", "Be brief.")` and verify the returned reply contains text. The test file's fake client confirms the correct parameters were sent.

### FR2: Return accurate token counts
Read three values from the response's `usage_metadata` attribute: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. Return these in a dict under `usage_metadata` with keys `input_tokens`, `output_tokens`, `total_tokens`. If `usage_metadata` is missing or incomplete, raise an error - never invent or estimate token counts, because LangSmith uses these numbers to calculate cost.

**Test:** Verify the returned dict contains `usage_metadata` with all three token counts matching the response object's values. The locked test checks that counts equal `{input_tokens: 12, output_tokens: 5, total_tokens: 17}` from the fake response.

### FR3: Retry on failure, up to 3 attempts
If `generate_content()` raises any exception (network error, 503 "model overloaded", timeout, etc.), wait and try again. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` - this gives 3 attempts total, with waits of approximately 1 second, then 2 seconds if needed. Log each retry attempt with the error message so we can see what happened.

**Test:** The fake client raises `RuntimeError("503 The model is overloaded")` once, then succeeds. Verify the function returns the successful response and that two calls were made in total. Another test raises errors 5 times and verifies exactly 3 calls were attempted.

### FR4: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts". The handler catches this and shows the user a friendly message.

**Test:** Configure the fake client to fail 5 times. Verify that `GeminiAPIError` is raised and that exactly 3 attempts were made (not 5).

### FR5: Measure total duration
Record the time when the function starts and when it finishes, including all retry attempts and wait times. Return this as `duration` in seconds (a float). This tells us how long the user actually waited.

**Test:** Call the function and verify the returned dict contains a `duration` key with a numeric value >= 0.

### FR6: Return empty string for missing reply text
If the response object has no text attribute, or the text is None or empty, return `""` for the `reply` field. The caller (handler.py) will decide how to handle it.

**Test:** Not explicitly tested in the locked tests, but the docstring specifies this behavior: `reply: the answer's text ("" if there is none)`.

## Guardrails (what must never happen)

### G1: API key must never be exposed
The key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client()`. It must never be printed to console, written to a log file, or included in any file. The `.env` file is in `.gitignore` and should never be staged for commit.

**Enforcement:** 
- The function reads the key with `os.getenv()` and uses it only as a parameter to `genai.Client()`.
- No print, log, or debug statements output the key.
- At Finish stage, we run the key check command on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`. If this finds anything, the commit is blocked.

### G2: Token counts must be real, never fabricated
Cost tracking depends on accurate token counts. The function reads them from `response.usage_metadata` and returns them unchanged. If metadata is missing, the function raises an error rather than returning zeros or guesses.

**Enforcement:**
- Extract counts directly: `response.usage_metadata.prompt_token_count`, etc.
- If `usage_metadata` doesn't exist or is None, let the AttributeError propagate or explicitly check and raise.
- No hardcoded fallback values like `0` or `-1`.

### G3: The @traceable decorator must remain unchanged
LangSmith's cost calculation depends on the decorator and the structure of the returned dict. Moving, modifying, or removing the `@traceable` line breaks observability.

**Enforcement:**
- The decorator line stays exactly as written in the given file.
- The function returns a dict (not a custom object or tuple) with keys `reply`, `usage_metadata`, and `duration`.
- The `usage_metadata` value is a dict with keys `input_tokens`, `output_tokens`, `total_tokens`.

## Summary

This module implements one function, `call_gemini()`, filling the empty body in `gemini_client.py`. Success means: tests pass, the CLI tool shows real answers with token counts, and `check.py` confirms the full system works. The function handles failures with retries, reports accurate usage for cost tracking, and keeps the API key secure.

**Word count:** ~850 words
