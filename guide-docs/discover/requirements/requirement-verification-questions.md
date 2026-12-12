# Requirement Verification Questions — Module 1

These questions cover the small gaps where the prompt doesn't fully specify what to build.
Each has options A–D plus "Other". My recommended option is marked ★ with a one-sentence reason.

---

## Q1: What should `call_gemini()` return when Gemini sends back an empty text field?

The docstring says `reply` should be `""` if there is no text. That matches the prompt rule.
But `handler.py` checks `if "reply" in result and result["reply"]` — an empty string is falsy,
so the handler would still return a reply to the employee. No question here; just confirming.

*(No answer needed — the docstring and the rules agree: return `""`. Noted as an assumption.)*

---

## Q2: Where should the retry decorator (`@retry`) go relative to `@traceable`?

The order of decorators changes what LangSmith sees. Two sensible options:

- **A.** `@traceable` on the outside, `@retry` on the inside (retry wraps the raw Gemini call,
  LangSmith traces the whole thing including retries as one span). ★ Recommended — LangSmith then
  sees one span per user message with the final token counts, which is what the cost dashboard needs.

- **B.** `@retry` on the outside, `@traceable` on the inside (each attempt is its own LangSmith span).
  This gives more detail but creates multiple spans per message and can inflate cost estimates.

- **C.** Put retry logic inside the function body with a manual loop, no `@retry` decorator.
  Avoids decorator-ordering complexity but means writing the back-off logic by hand.

- **D.** Use `@retry` only; remove `@traceable`.
  Not allowed — the prompt says keep `@traceable` as-is.

- **Other (please describe):**

[Answer]: A — @traceable wraps the whole retry; LangSmith sees one span per message with the final tokens and cost.

---

## Q3: Should `duration` measure only the successful final call, or the total wall-clock time including all retries?

- **A.** Total wall-clock time from the first attempt to the final result, including waits. ★ Recommended —
  this is what `handler.py` shows the employee as "seconds", so it should reflect the real wait.

- **B.** Only the duration of the last (successful) attempt.

- **C.** Sum of all attempt durations, excluding the wait time between them.

- **D.** It doesn't matter as long as it's a non-negative float.

- **Other (please describe):**

[Answer]: A — Total wall-clock time including all retries and waits, as the docstring says "including any retries".

---

## Assumptions I am already making (no answer needed)

1. `MODEL_NAME = "gemini-3.5-flash-lite"` stays exactly as given, even though this model name may
   not exist yet on the public Gemini API. The live test (`RUN_LIVE=1`) is out of scope for Module 1.

2. `os.getenv("GEMINI_API_KEY")` is called at call time (inside the function), not at import time,
   so a missing key doesn't crash on startup.

3. The `wait_exponential(multiplier=1, min=1, max=4)` values come directly from the prompt rules.
   I will not adjust them.

4. Any exception from `generate_content` (not just specific HTTP errors) is retried, because the
   tests use a plain `RuntimeError` as the simulated failure, and tenacity retries all exceptions
   by default.

5. I will not change `pyproject.toml`, `tests/test_module1.py`, or any given file.

6. No extra logging for each retry attempt — the existing `@traceable` line already records the call,
   and the logger instance at the top of `gemini_client.py` is only for demonstration. The key and
   settings are never logged.
