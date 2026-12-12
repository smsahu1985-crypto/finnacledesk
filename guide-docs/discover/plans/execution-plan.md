# Execution Plan — Module 1

## Summary

This module has one deliverable: fill the body of `call_gemini()` in `gemini_client.py`. The function signature, imports, decorators, and exception class are already given; only the function body is missing.

## Files to Change

### `gemini_client.py`
**Current state:** The function raises `NotImplementedError("Module 1: fill in call_gemini()")`.

**Changes:**
1. Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
2. Wrap the `generate_content()` call with tenacity's `@retry` decorator for automatic retries
3. Call `client.models.generate_content()` with the model name, message text, and system instruction config
4. Capture the start time before the call and the end time after, to measure total duration including retries
5. Extract the reply text (or `""` if none) and the three token counts from `response.usage_metadata`
6. Return a dict with `reply`, `usage_metadata` (nested dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`
7. If all retry attempts fail, raise `GeminiAPIError` with a short message

**Decorator order:** The existing `@traceable` line stays on top. The `@retry` decorator goes below it (inside), so LangSmith traces the entire retry sequence as one span.

## Tests to Write

No new test files. The locked tests in `tests/test_module1.py` already cover:
- Reply text extraction
- Token count accuracy
- Correct arguments sent to Gemini
- Duration measurement
- One retry on transient failure
- Give-up after 3 attempts

If I want to add extra tests (optional), they would go in a new file like `tests/test_module1_extra.py`, not in the locked file.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` — all 6 non-live tests must pass
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` — must print a reply with real token counts > 0
3. **Full check:** `uv run check.py` — all 7 checks must pass (env settings, endpoints, Gemini, LangSmith, handler)

The live test (`test_live_gemini_answers`) is skipped by default because it calls the real Gemini API. It's out of scope for Module 1; I will not run it.

## What I Will Not Do

- Change any given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`
- Change the imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` line in `gemini_client.py`
- Add logging for each retry attempt (the `@traceable` line is sufficient)
- Handle image attachments or multi-turn history (out of scope for Module 1)
- Run the live test with a real API key (it's marked for later verification)

## Work Estimate

This is **one small unit of work**: fill one function body, about 15–20 lines of code. The retry decorator and the LangSmith tracing are already set up; I'm just connecting the pieces. Expected time: 10 minutes to write, 5 minutes to test.

---

**Execution plan ready for student approval.**
