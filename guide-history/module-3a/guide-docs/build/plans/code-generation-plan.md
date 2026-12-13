# Code Generation Plan: Module 3b

## Step 1: Implement the guard function
- [x] Import `re` module at the top of `guard.py`
- [x] Write regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` flag to match staff IDs
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Compare each found ID to asker_id (case-insensitive)
- [x] If any ID doesn't match asker_id, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- [x] If no other IDs found, return `None`

## Step 2: Implement the agent state structure
- [x] Import required types: `TypedDict`, `Annotated` from typing
- [x] Import from langgraph: `StateGraph`, `START`, `END`
- [x] Import from langgraph.graph.message: `add_messages` for the reducer
- [x] Import `Content` from `google.genai.types`
- [x] Import `ClientSession` from `mcp`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` TypedDict with fields:
  - `conversation`: list of Content objects
  - `steps`: list of step dicts
  - `reply`: str
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list of dicts with name and data

## Step 3: Implement the model step
- [x] Define `model_step(state: AgentState, session: ClientSession) -> AgentState` 
- [x] Get available tools with `await list_tools(session)`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Append the model's Content to conversation
- [x] Extract the reply text from result
- [x] Update ai_calls counter (increment by 1)
- [x] Add input/output/total tokens to state counters
- [x] Append `ai_step(state["ai_calls"], result)` to steps
- [x] Store tool_calls in state for the routing decision
- [x] Return updated state

## Step 4: Implement the tool step
- [x] Define `tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState`
- [x] Get tool_calls from previous model result (stored in state)
- [x] For each tool call:
  - [x] Time the call with `time.time()`
  - [x] Call `await call_tool(session, call.name, call.args, asker_id)`
  - [x] Handle both success and exception cases
  - [x] Append `tool_step(call.name, result, seconds)` to steps
  - [x] Append `{"name": call.name, "data": result}` to tool_results (only if not exception)
- [x] Create tool reply message with `tool_reply(calls_and_results)`
- [x] Append tool reply Content to conversation
- [x] Return updated state

## Step 5: Implement the routing function
- [x] Define `should_continue(state: AgentState) -> str`
- [x] Check if `state.get("tool_calls")` exists and is not empty
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both conditions true, return `"tools"`
- [x] Otherwise return `END`

## Step 6: Build and wire the LangGraph
- [x] Create `StateGraph(AgentState)`
- [x] Add "model" node with model_step function (wrap to pass session)
- [x] Add "tools" node with tool_step function (wrap to pass session and asker_id)
- [x] Add conditional edge from "model": use `should_continue` to route to "tools" or END
- [x] Add edge from "tools" back to "model"
- [x] Set entry point from START to "model"
- [x] Compile the graph

## Step 7: Implement the answer function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Create initial user message: `Content(role="user", parts=[Part(text=text)])`
- [x] Build initial state with conversation=[user_message], all counters at 0, empty lists
- [x] Create closure functions for model_step and tool_step that capture session and asker_id
- [x] Build the graph with closures
- [x] Invoke graph with initial state
- [x] Extract final state
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

## Step 8: Test and verify
- [x] Run `uv run pytest tests/test_module3b.py -v` to see detailed test results
- [x] Fix any failures revealed by tests
- [x] Run the 5 success criteria commands
- [x] Run `uv run check.py` to verify code style
