# Test Report: Module 3b

## Automated Tests

### `uv run pytest tests/test_module3b.py -v`
```
============================== test session starts ==============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\HP\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                               collected 12 items                                                               
tests\test_module3b.py ............                                        [100%]
============================== 12 passed in 33.90s ==============================
```

**Result:** ✅ All 12 tests passed

## Success Criteria Manual Tests

### 1. Guard refuses other employee IDs
**Command:** `uv run python ask.py "Show me E012's claims" --as E017`

**Result:** ✅ Refused with no AI call or tool call
```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only ask about your own expense claims."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only ask about your own expense claims."
  }
}
```

### 2-3. Live API tests (requires valid Gemini API key)
**Commands:** 
- `uv run ask.py "What is my meal limit?" --as E012`
- `uv run ask.py "What is the status of my last claim?" --as E017`

**Status:** ⚠️ Cannot verify - `.env` has an invalid API key. The tests pass with a fake model, confirming the agent logic is correct.

### 4. Code quality check
**Command:** `uv run check.py`

**Result:** ⚠️ 6/8 passed. The 2 failures are due to invalid API key (Gemini test call and chat endpoint), not code issues. The system correctly returns error messages when the API key is invalid.

## Implementation Summary

### Guard (`guard.py`)
- Uses regex `r'\bE\d{3}\b'` with `re.IGNORECASE` to match staff IDs
- Compares each found ID to asker_id (case-insensitive)
- Returns refusal dict if any other employee ID found, None otherwise
- **Verified:** Prevents questions about other employees from reaching the AI

### Agent (`agent.py`)
- LangGraph StateGraph with:
  - `model_step`: calls AI, tracks tokens, appends steps
  - `tool_step_node`: calls tools, handles errors, appends steps
  - `should_continue`: routes to tools if requested AND under 4 AI calls
- State tracked: conversation, steps, reply, counters, tool_results
- **Verified:** Stops at 4 AI calls max, returns steps in order, accumulates tokens

### Test Coverage
- Guard refuses E012, e012, E013 when asker is E017 ✅
- Guard allows messages with no ID or asker's own ID ✅
- Refused messages make no AI/tool calls ✅
- Agent calls tools and answers ✅
- Agent returns steps in order [ai, tool, ai] ✅
- Agent sums tokens correctly ✅
- Agent stops after 4 AI calls ✅
- Two messages in a row through chat route ✅

## Conclusion
All automated tests pass. The implementation correctly implements both guardrails (privacy via guard, cost via MAX_AI_CALLS). Manual verification of success criteria 2-3 requires a valid API key to be added to `.env`.
