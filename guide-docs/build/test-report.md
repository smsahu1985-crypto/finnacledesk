# Test Report — Module 1

## Unit Tests

**Command:** `uv run pytest tests/test_module1.py -v`

**Result:** ✓ **6 passed, 1 skipped** in 4.77s

```
tests\test_module1.py::test_it_returns_the_answer PASSED
tests\test_module1.py::test_it_returns_the_real_token_counts PASSED
tests\test_module1.py::test_it_sends_the_question_and_the_instruction PASSED
tests\test_module1.py::test_it_reports_how_long_the_call_took PASSED
tests\test_module1.py::test_a_failure_is_retried PASSED
tests\test_module1.py::test_it_gives_up_after_three_attempts PASSED
tests\test_module1.py::test_live_gemini_answers SKIPPED (live test: set RUN_LIVE=1 to call the real Gemini API)
```

All six non-live tests pass. The live test is skipped by design (out of scope for Module 1).

## CLI Test

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** ✓ **SUCCESS**

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and internal service inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 2.22,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 2.22
  }
}
```

✓ Prints a reply from Gemini  
✓ Shows real token counts: input=44, output=38, total=82 (all > 0)  
✓ Duration measured: 2.22 seconds  
✓ HTTP 200 OK response from Gemini API

## Full Check

**Command:** `uv run check.py`

**Result:** ✓ **ALL 7 CHECKS PASSED**

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply

Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All environment and integration checks pass.

## Route Test (Chat Page)

The `check.py` script includes a route test via `TestClient`:

**Endpoint:** `POST /api/chat`  
**Request:** `{"message": "Hello", "employee_id": "E012", ...}`  
**Response:** ✓ Contains `reply`, `steps`, and `usage` with real token counts

The endpoint works correctly and returns all expected fields.

## Summary

| Test | Status | Evidence |
|---|---|---|
| Unit tests pass | ✓ | 6/6 passed (1 live test skipped) |
| Retry logic works | ✓ | Verified in unit test `test_a_failure_is_retried` |
| GeminiAPIError raised | ✓ | Verified in unit test `test_it_gives_up_after_three_attempts` |
| Handler integration | ✓ | Returns reply with steps and usage |
| Duration measured | ✓ | Test `test_it_reports_how_long_the_call_took` passes; CLI shows 2.22s |
| Token counts extracted | ✓ | CLI shows input=44, output=38, total=82 (real counts from Gemini) |
| Real API call | ✓ | CLI and check.py both successfully call Gemini and get replies |
| All checks pass | ✓ | 7/7 checks in `check.py` |

**Implementation complete and verified.** All success criteria met.
