# Execution Plan - Module 1: Gemini Client Implementation

## Files to Change

### 1. `gemini_client.py` - Add implementation to `call_gemini()`
**Current state:** The function body contains only `raise NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes:**
- Create an inner function decorated with `@retry` from tenacity to handle the actual API call with automatic retries
- Measure start time before the retry logic begins
- Inside the retry function: create Gemini client with API key, call `generate_content()` with the model, message text, and system instruction config
- Extract reply text from the response (use empty string if none)
- Extract token counts from `response.usage_metadata` and validate they exist
- Return the reply and token counts
- After the retry function completes, calculate duration
- If all retries fail, catch the exception and raise `GeminiAPIError` with a clear message
- Log each retry attempt for visibility

**Why this file:** This is the only application code file that needs changes. All other files (handler, main, tests, check) are given and work already.

## Tests to Write

No new test files needed. The module's tests are in `tests/test_module1.py` and are locked - we cannot change them. They already cover:
- Returning the answer text
- Returning real token counts
- Sending correct parameters (model, contents, config with system instruction)
- Measuring duration
- Retrying on failure
- Stopping after 3 attempts
- Live Gemini call (skipped unless RUN_LIVE=1)

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module1.py` - should show all tests passed except the live test (skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - should print a JSON response with reply text and usage showing real token counts > 0
3. `uv run check.py` - should show all 7 checks PASS

## What We Will NOT Do

- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, or `tests/test_module1.py` stay as they are
- **Not adding new dependencies:** All required packages (google-genai, tenacity, langsmith, etc.) are already in `pyproject.toml`
- **Not adding configuration:** The `@traceable` decorator is already configured correctly; we're not adding logging configuration beyond using the existing logger
- **Not handling conversation history:** Module 1 sends only the current message; history handling comes in Module 3
- **Not handling images:** Module 1 is text-only; `handler.py` already rejects image attachments
- **Not creating .env:** The environment file already exists with the required keys; `check.py` validates it

## Summary

This is a one-file change: fill the body of `call_gemini()` in `gemini_client.py`. The function wraps the Gemini API call with retry logic, extracts the response text and token counts, measures total duration, and raises `GeminiAPIError` if all attempts fail. Success means the locked tests pass, the CLI returns real answers with token counts, and all system checks pass.
