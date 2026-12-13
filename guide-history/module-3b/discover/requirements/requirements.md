# Requirements: Module 3b - Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: one that refuses questions about other employees' data before any AI call, and one that limits the agent to 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employee IDs
The guard detects staff IDs in the message text (pattern: E followed by 3 digits, case-insensitive, e.g., E012 or e012). If any detected ID is not the asker's own ID, return a refusal dict with `{"title": "...", "reason": "..."}`. Otherwise return `None` to allow the message through.

**How tested:** Tests pass messages with E012/e012 when asker is E017 (refused) and with no ID or E017's own ID when asker is E017 (allowed). The refused message shows a refusal step with no AI call or tool call.

### FR2: Agent runs a tool-calling loop
The agent is a LangGraph StateGraph with:
- **Model step**: calls `call_model()` with the conversation and available tools; appends the model's reply to conversation; increments ai_calls counter; records an ai_step.
- **Tool step**: calls each requested tool via `call_tool()`; appends tool results to conversation using `tool_reply()`; records a tool_step for each tool.
- **Routing edge**: after model step, go to tool step if the model asked for tools AND ai_calls < 4; otherwise END. After tool step, return to model step.

**How tested:** Test runs a fake model that asks for `get_my_expense_claims` once then answers. The result has 2 AI calls, the reply text, steps in order [ai, tool, ai], and the tool's data in tool_results.

### FR3: Agent stops after 4 AI calls
The ai_calls counter increments with each `call_model()`. The routing edge checks this counter: if ai_calls reaches MAX_AI_CALLS (4), route to END even if the model asked for more tools.

**How tested:** Test uses a fake model that never stops asking for tools. The agent makes at most 4 AI calls and stops.

### FR4: Return reply with steps in order
The agent returns a dict with: `reply` (final text or empty string), `steps` (list of ai_step and tool_step dicts in the order they happened), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` (list of `{"name": tool_name, "data": tool_data}`).

**How tested:** Test checks that steps list is `["ai", "tool", "ai"]` and that tokens are summed correctly (200 input, 40 output, 240 total for 2 AI calls).

## Guardrails

### G1: Code-enforced privacy (guard)
No question about another employee's claims reaches the AI model. The guard runs first in `handler.py` and returns a refusal dict before `agent.answer()` is called. This cannot be bypassed by prompt injection because it's checked in code.

**How enforced:** Regex matches E\d{3} (case-insensitive) in message text. Any match other than asker_id triggers immediate refusal. Handler returns the refusal response without calling the agent.

### G2: Code-enforced cost limit (agent)
No message causes more than 4 AI calls. The agent tracks ai_calls in state and the routing edge refuses to call tools when the limit is reached.

**How enforced:** `ai_calls` counter in state increments in the model step. Routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END, stopping the loop. This cannot be overridden by the model's output.

## Out of Scope
- Conversation memory (remembering earlier messages)
- Questions back to the user (asking for clarification mid-conversation)
- YAML allow-list for permitted staff IDs
- Error recovery or retry logic beyond what `model_tools.py` already does

## Success Criteria
1. All tests in `tests/test_module3b.py` pass
2. `ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
5. `uv run check.py` passes all checks
