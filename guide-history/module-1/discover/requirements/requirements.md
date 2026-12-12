# Requirements — Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can ask Google's Gemini model a question and report the real token counts that Google charges for. The function must retry when Gemini is busy, give up after three tries, and measure how long the whole exchange takes, so employees see accurate wait times and the desk tracks its AI costs correctly.

## Functional Requirements

### FR1: Call Gemini with the right arguments

`call_gemini()` creates a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant `"gemini-3.5-flash-lite"`)
- `contents=message_text` (the employee's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the fake client receives the correct model name, message text, and system instruction.

### FR2: Return the reply text

The function reads the reply text from the response's `.text` attribute and returns it in the dict as `reply`. If the response has no text, `reply` is `""` (an empty string, not None).

**Test:** `test_it_returns_the_answer` asserts that `call_gemini(...)[' reply"]` equals the fake Gemini's answer text.

### FR3: Return the real token counts

The function reads three token counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`
- `total_token_count` → returned as `total_tokens`

These go into the returned dict's `usage_metadata` field as a nested dict with those three keys. LangSmith reads these values to calculate cost; they must never be estimated or invented.

**Test:** `test_it_returns_the_real_token_counts` asserts that the returned `usage_metadata` dict exactly matches the fake response's counts.

### FR4: Retry on failure, up to 3 attempts total

If `generate_content()` raises any exception, the function waits a little and tries again. It makes at most **3 attempts in all** (not 3 retries after the first try — 3 total). The wait grows each time: tenacity's `wait_exponential(multiplier=1, min=1, max=4)` means 1 second before the second try, up to 4 seconds before the third.

The retry decorator is applied **inside** the `@traceable` decorator (the traceable line stays exactly as given), so LangSmith sees one span per message, not one span per attempt.

**Test:** `test_a_failure_is_retried` gives the fake client a plan of [fail once, then succeed] and asserts that it was called twice. `test_it_gives_up_after_three_attempts` gives it five failures and asserts it was called exactly three times.

### FR5: Raise GeminiAPIError after all retries fail

If all 3 attempts fail, the function raises `GeminiAPIError` (the given exception class) with a short message like `"Gemini unavailable after 3 attempts"`. The handler catches this and shows the employee a friendly message.

**Test:** `test_it_gives_up_after_three_attempts` uses `pytest.raises(GeminiAPIError)` to confirm the exception is raised.

### FR6: Measure the total duration

The function captures the wall-clock time from the moment it starts to the moment it returns, **including all retry waits**. This goes in the returned dict as `duration` (a float, in seconds). The handler shows this to the employee as "seconds", so it must reflect the real wait they experienced.

**Test:** `test_it_reports_how_long_the_call_took` asserts that `duration` is a number ≥ 0.

## Guardrails

### G1: The API key is never exposed

- The key is read from `os.getenv("GEMINI_API_KEY")` at call time (not import time), so a missing key doesn't crash the application on startup.
- The key is never printed, logged, or written into any file, including logs, test output, or trace metadata.
- Code enforcement: no `print(api_key)`, no `logger.info(api_key)`, no string interpolation of the key into messages. The tests use a fake key `"test-key-not-real"`, which is safe; the real key stays in `.env` and is git-ignored.

**Test:** Manual inspection of the code and the finish checklist's key-search command: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Given code is unchanged

The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) and the given parts of `gemini_client.py` (imports, `MODEL_NAME`, `GeminiAPIError`, the `@traceable` line) must not change. This ensures the desk's other pieces keep working and the tests stay locked.

**Test:** Manual diff review before commit; the checklist confirms only `gemini_client.py` changes.

### G3: The @traceable decorator stays in place

The `@traceable` line above `call_gemini()` must remain exactly as given, so LangSmith records each call with its model name, tokens, and cost. The retry logic happens inside the traced function, so LangSmith sees the final outcome, not each individual attempt.

**Test:** Visual inspection of the decorator in the code; the checklist confirms it.

## Out of Scope

- Multi-turn conversations (Module 3)
- Image attachments (later module)
- Streaming responses (not in the scope of this course)
- Custom retry strategies beyond the specified exponential back-off
- Logging each retry attempt (the `@traceable` line is enough; no extra logs)

---

**Verification Summary**

All requirements have direct test coverage in `tests/test_module1.py` except the guardrails, which are verified by manual inspection and the finish checklist. The module is done when `uv run pytest tests/test_module1.py` passes, `uv run ask.py` shows real token counts > 0, and `uv run check.py` passes every line.
