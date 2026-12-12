# Code Generation Plan — Module 1

## Overview

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`. The function already has its signature, docstring, and the `@traceable` decorator. I will add the `@retry` decorator and implement the function body.

## Steps

### Step 1: Add the retry decorator
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` on the line immediately below `@traceable` and above `def call_gemini(...)`
- [x] This decorator goes **inside** the `@traceable` wrapper, so LangSmith sees one span per message, not one per retry attempt

### Step 2: Capture the start time
- [x] At the top of the function body, capture the wall-clock start time with `start_time = time.time()`
- [x] This timing must wrap the entire try/retry sequence to measure the total duration the employee waits

### Step 3: Create the Gemini client
- [x] Inside a try block, create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This reads the key from the environment at call time, not import time

### Step 4: Call generate_content
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] The retry decorator handles any exceptions automatically, so no manual try/except for retries is needed here

### Step 5: Extract the reply text
- [x] Get the reply text: `reply_text = response.text if hasattr(response, 'text') and response.text else ""`
- [x] This handles the case where Gemini returns no text (empty reply)

### Step 6: Extract the token counts
- [x] Read the three token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build the usage dict: `usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

### Step 7: Calculate the duration
- [x] Capture the end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

### Step 8: Return the result dict
- [x] Return `{"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

### Step 9: Handle complete failure after all retries
- [x] Add an `except Exception as e:` block to catch any exception that survives all 3 retry attempts
- [x] Inside the except block, raise `GeminiAPIError(f"Gemini unavailable after 3 attempts: {str(e)}")`
- [x] This converts any low-level exception into the custom error that `handler.py` knows how to handle

### Step 10: Verify the implementation
- [x] Confirm the `@traceable` line is unchanged
- [x] Confirm no code prints, logs, or exposes the API key
- [x] Confirm the function signature and docstring are unchanged

## Checklist Cross-Reference

| Checklist item | Implementation step |
|---|---|
| The call uses `genai.Client(...).models.generate_content(...)` | Steps 3, 4 |
| The retry allows 3 attempts with exponential wait | Step 1 |
| The `@traceable` line stays as-is | Step 1 (decorator order), Step 10 (verification) |

---

**Code generation plan ready for student approval.**
