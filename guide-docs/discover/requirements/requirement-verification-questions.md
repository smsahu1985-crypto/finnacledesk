# Requirement Verification Questions

## Question 1: Staff ID pattern matching
When detecting staff IDs in the guard, should we match:
- A) Only the exact pattern E\d{3} (capital E + exactly 3 digits), case-insensitive
- B) Any word starting with E followed by digits (E12, E0123, etc.)
- C) E followed by exactly 3 digits, but also handle spaces (E 012)
- D) Other (please describe)

**Recommended:** A
**Reason:** The tests show E012 and e012, suggesting the pattern is E + 3 digits, case-insensitive. The handbook data likely uses this consistent format.

[Answer]:

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E017's claims"), should we:
- A) Refuse if ANY mentioned ID is not the asker's
- B) Refuse only if ALL mentioned IDs are not the asker's
- C) Allow if the asker's ID is among those mentioned
- D) Other (please describe)

**Recommended:** A
**Reason:** The guardrail's purpose is to prevent any access to other employees' data. Even if the asker mentions their own ID alongside another's, they're still asking about someone else's claims.

[Answer]:

## Question 3: LangGraph state structure
For the agent's state, should we track:
- A) Conversation (list of Content objects), steps, reply, counters (ai_calls, tokens), tool_results
- B) Only the conversation and ai_calls counter, computing everything else at the end
- C) Minimal state with conversation only, tracking counters in function scope
- D) Other (please describe)

**Recommended:** A
**Reason:** We need to accumulate steps, tokens, and tool_results as we go, so they're available in the final return. LangGraph state makes this clean.

[Answer]:

## Question 4: Tool call error handling
When a tool call fails (raises an exception), should the agent:
- A) Pass the error to the model in tool_reply() and let it decide what to do
- B) Stop immediately and return an error to the user
- C) Retry the tool call once before passing the error to the model
- D) Other (please describe)

**Recommended:** A
**Reason:** `model_tools.py` already handles errors by putting them in `tool_reply()` with `{"error": str(result)}`. The model can then decide to try a different approach or tell the user it couldn't complete the request.

[Answer]:

## Question 5: Edge routing decision
The edge after the model step should route to:
- A) Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS; otherwise END
- B) Tool step if tool_calls exist (regardless of ai_calls); END otherwise
- C) Tool step if tool_calls exist; END if no tool_calls OR ai_calls >= MAX_AI_CALLS
- D) Other (please describe)

**Recommended:** C
**Reason:** We want to stop at the limit even if the model keeps asking for tools. The routing happens after incrementing ai_calls in the model step, so we check the limit before deciding to call more tools.

[Answer]:

## Question 6: Refusal message wording
For the guard's refusal, should the message be:
- A) Generic: "You can only ask about your own expense claims."
- B) Specific: "You cannot access E012's claims. You can only ask about your own claims (E017)."
- C) Minimal: "Access denied."
- D) Other (please describe)

**Recommended:** A
**Reason:** Generic is safer (doesn't reveal whether the other ID exists) and clearer about the policy, while still being friendly for the help desk context.

[Answer]:

---

## Assumptions

1. **Staff ID format is consistent:** All employee IDs follow E\d{3} pattern (E012, E017, etc.), both in the data and in user messages.

2. **Case-insensitive matching:** Users might type "e012" or "E012", and both should be caught by the guard.

3. **The guard only checks the text:** We don't need to scan message history or other fields, just the current message text.

4. **LangGraph returns the final state:** After the graph runs, we extract reply, steps, counters, and tool_results from the state to return as a dict.

5. **Model's Content objects are opaque:** We keep them in the conversation list exactly as `call_model()` returns them, without inspecting or modifying their internal structure.

6. **Tools run sequentially:** If the model asks for multiple tools in one turn, we call them one by one (not in parallel), accumulating their results.
