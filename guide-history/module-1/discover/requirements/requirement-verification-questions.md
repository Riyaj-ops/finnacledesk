# Requirements Verification Questions - Module 1

Please answer each question below. Mark your chosen option and add any notes after `[Answer]:`.

---

## Question 1: Retry behavior on transient errors

When Gemini returns a temporary error (like 503 "model overloaded"), the function should retry. Which errors should trigger a retry?

**Options:**
- A. Retry on any exception from `generate_content()` (Recommended)
- B. Retry only on specific error codes (503, 429, 500)
- C. Retry only on network/connection errors
- D. Other (please describe)

**Why A is recommended:** The tests show that any `RuntimeError` should trigger a retry. Without inspecting error types in production, retrying all exceptions is safer and simpler for Module 1.

[Answer]: A

---

## Question 2: What to return when the response has no text

If Gemini's response object exists but has no text (empty or None), what should `call_gemini()` return for the "reply" field?

**Options:**
- A. Empty string `""` (Recommended)
- B. A default message like "No response from AI"
- C. Raise an error
- D. Other (please describe)

**Why A is recommended:** The docstring says `reply: the answer's text ("" if there is none)`. An empty string lets the caller decide how to handle it.

[Answer]: A

---

## Question 3: Error message content for GeminiAPIError

When all 3 attempts fail, the function raises `GeminiAPIError`. What should the error message contain?

**Options:**
- A. Generic message: "Gemini API unavailable after 3 attempts" (Recommended)
- B. Include the last exception's message
- C. Include retry count and timings
- D. Other (please describe)

**Why A is recommended:** The requirement says "raise GeminiAPIError with a short message". handler.py already shows a friendly message to users, so the exception message just needs to identify the problem for logging.

[Answer]: A

---

## Question 4: Duration measurement scope

The function must return `duration`: the seconds the call took. Should this include retry wait times?

**Options:**
- A. Yes, measure total time including all retries and waits (Recommended)
- B. No, measure only successful call time
- C. Measure and return both total and call time
- D. Other (please describe)

**Why A is recommended:** The docstring says "the seconds the call took, including any retries". This gives the most accurate picture of how long the user waited.

[Answer]: A

---

## Question 5: Handling response without usage_metadata

If the response object doesn't have `usage_metadata`, or the counts are missing, what should happen?

**Options:**
- A. Raise an error - this indicates a problem with the API (Recommended)
- B. Return zeros for all token counts
- C. Return None for usage_metadata
- D. Other (please describe)

**Why A is recommended:** Token counts are required for cost tracking in LangSmith. Missing metadata means something went wrong, and the function should fail rather than return fake data.

[Answer]: A

---

## Question 6: Logging during retries

Should `call_gemini()` log retry attempts?

**Options:**
- A. Yes, log each retry with the error (Recommended)
- B. No, tenacity will handle logging
- C. Log only the final failure
- D. Other (please describe)

**Why A is recommended:** For a learning project, seeing retry behavior helps understand what's happening. The logger is already configured in the file.

[Answer]: A

---

## Assumptions I'm Making

Based on the task description and existing code, I'm assuming:

1. **The `@traceable` decorator works with the returned dict structure** - LangSmith reads `usage_metadata` from the dict we return, with keys `input_tokens`, `output_tokens`, `total_tokens`.

2. **Environment variable `GEMINI_API_KEY` exists** - The `.env` file already has this set, and `check.py` validates it.

3. **The tenacity decorator goes inside the function** - Since we need to measure total duration including retries, the timing wrapper goes around the retry logic.

4. **Error handling is permissive** - Any exception during `generate_content()` triggers a retry; we don't distinguish error types in Module 1.

5. **Thread safety is not required** - The function will be called sequentially from web requests; no concurrent calls to worry about.

Please confirm these assumptions or let me know if any need adjustment.
