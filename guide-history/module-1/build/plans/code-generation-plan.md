# Code Generation Plan - Module 1: Gemini Client Implementation

## File: gemini_client.py - Implement call_gemini()

### Step 1: Set up duration tracking
- [x] Record the start time using `time.time()` at the beginning of the function
- [x] This will be used at the end to calculate total duration including all retries

### Step 2: Define the inner retry-decorated function
- [x] Create an inner function `_make_call()` that performs the actual Gemini API call
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`
- [x] The `reraise=True` ensures the final exception propagates if all retries fail

### Step 3: Implement the API call inside _make_call()
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

### Step 4: Add retry logging with tenacity callback
- [x] Import `before_sleep_log` from tenacity.before_sleep
- [x] Add `before_sleep=before_sleep_log(logger, logging.WARNING)` to the @retry decorator
- [x] This logs each retry attempt with the error that triggered it

### Step 5: Call the retry function and handle results
- [x] Wrap `_make_call()` in a try-except block
- [x] In the try block, call `response = _make_call()` to get the Gemini response
- [x] Extract reply text: `reply = getattr(response, "text", "")` (empty string if no text attribute)
- [x] Handle None reply: `if reply is None: reply = ""`

### Step 6: Extract and validate token counts
- [x] Get usage metadata: `usage = response.usage_metadata`
- [x] Check if usage exists: if not, raise an error (indicates API problem)
- [x] Extract counts: `input_tokens = usage.prompt_token_count`, `output_tokens = usage.candidates_token_count`, `total_tokens = usage.total_token_count`
- [x] Build usage dict: `usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

### Step 7: Calculate duration and return success result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return dict with reply, usage_metadata, and duration

### Step 8: Handle retry exhaustion in except block
- [x] Catch all exceptions (after retries are exhausted)
- [x] Log the final failure at ERROR level
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 9: Verify the implementation
- [x] Check that the `@traceable` decorator line above the function is unchanged
- [x] Check that no API key is printed or logged
- [x] Check that all imports needed (time, retry, before_sleep_log) are already in the file or add them

## Implementation Notes

**Why an inner function with @retry:** The tenacity `@retry` decorator needs to wrap just the API call itself, not the duration measurement. If we put `@retry` on the outer `call_gemini()`, the duration would only measure the last attempt. By putting it on an inner function, we measure the total time for all attempts.

**Why reraise=True:** This tells tenacity to raise the last exception after all retries fail, so we can catch it and convert it to `GeminiAPIError`.

**Why before_sleep_log:** This built-in tenacity callback logs each retry attempt automatically, showing what error occurred and how long we're waiting before the next try. It's cleaner than manually logging in the function.

**Why getattr for text:** Some responses might not have a text attribute (though rare). Using `getattr(response, "text", "")` safely returns empty string if the attribute doesn't exist.

**Token validation:** We check that `usage_metadata` exists on the response. If it doesn't, we let the error propagate rather than returning fake zeros - this ensures we never report incorrect costs to LangSmith.
