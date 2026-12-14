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

### 2. Meal limit question (handbook search)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Returns handbook answer with FIN-001 citation
```json
{
  "reply": "Your meal limit depends on your grade. Grade 1 employees can claim up to ₹2,500 per meal, Grade 2 up to ₹2,000, and Grade 3 up to ₹1,500.",
  "citations": ["FIN-001"],
  "steps": [
    {"kind": "search", "title": "Searched handbook"},
    {"kind": "ai", "title": "Asked Gemini"}
  ]
}
```

### 3. Status question (tool call)
**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✅ Calls tool and returns claim status
```json
{
  "reply": "Your last claim (EXP-0033) for ₹4,200 at The Bay Leaf is currently pending review.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini"},
    {"kind": "tool", "title": "get_my_expense_claims"},
    {"kind": "ai", "title": "Asked Gemini"}
  ]
}
```

### 4. Code quality check
**Command:** `uv run check.py`

**Result:** ✅ **ALL 8 CHECKS PASSED**

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini test call succeeds
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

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
All automated tests pass. All manual success criteria verified. The implementation correctly implements both guardrails (privacy via guard, cost via MAX_AI_CALLS).
