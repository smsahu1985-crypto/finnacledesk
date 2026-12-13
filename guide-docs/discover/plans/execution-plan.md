# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)`

**How:** Use regex to find all staff IDs (pattern `E\d{3}`, case-insensitive) in the message text. If any found ID doesn't match the asker_id (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`. Otherwise return `None`.

**Why this order:** The guard runs before the agent in `handler.py`, so it makes sense to implement it first. It's also simpler (no LangGraph), so we can test it independently before moving to the agent.

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph

**How:** 
- Define state as a TypedDict with: conversation (list), steps (list), reply (str), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- Create model_step node: list tools, call model, append response to conversation, increment counters, append ai_step
- Create tool_step node: for each tool call, call it via call_tool, collect results, append tool_reply to conversation, append tool_step for each
- Create routing function: after model step, route to "tools" if tool_calls exist and ai_calls < MAX_AI_CALLS, else END
- Build graph: add nodes, add conditional edge from model to tools/END, add edge from tools back to model
- Compile and invoke with initial state

**Why this order:** After the guard works, we build the agent. The agent is more complex and needs the full graph structure before it can be tested.

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module3b.py` already covers:
- Guard refusing other employee IDs (3 test cases)
- Guard allowing no ID or asker's own ID (3 test cases)  
- Guard preventing AI/tool calls when refusing (1 test case through handler)
- Agent calling tools and answering (1 test case)
- Agent returning steps in order (1 test case)
- Agent summing tokens correctly (1 test case)
- Agent stopping at 4 AI calls (1 test case)
- Two messages through the chat page route (1 test case)

We'll verify with the success criteria commands after tests pass:
1. `uv run pytest tests/test_module3b.py`
2. `uv run ask.py "What is my meal limit?" --as E012`
3. `uv run ask.py "What is the status of my last claim?" --as E017`
4. `uv run ask.py "Show me E012's claims" --as E017`
5. `uv run check.py`

## What We Will NOT Do

- Change any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`)
- Change the locked test file (`tests/test_module3b.py`)
- Add conversation memory across messages
- Add ability to ask clarifying questions back to the user
- Add a YAML allow-list for permitted staff IDs
- Add retry logic or advanced error handling
- Add any new MCP tools or modify existing ones
- Change the pinned `langgraph` version (stays at 1.2.16)

## Implementation Order

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run all tests and success criteria checks
4. Fix any issues before marking complete
