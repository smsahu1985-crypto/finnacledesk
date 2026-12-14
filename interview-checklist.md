# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. 
module 1 - The chat page is where you interact with Frontier. The server handles requests, security and databases. `handle()` receives your message and passes it to the agent. The agent understands your request and decides what needs to be done, while tools execute tasks like searching news and retrieving research.

module 3b - The system uses a guarded MCP architecture where incoming requests first pass through guard.py before reaching the LLM. Once validated, the model runs inside a capped 4-step tool loop (agent.py) to fetch policy rules and query data via MCP tools, like retrieving Karan's claim steps.

We separate these responsibilities to keep the system organised and maintainable. I wouldn't add multiple agents, microservices, vector databases or knowledge graphs initially. One backend, one agent and a few tools are enough.

2. 
module 2 - We verify answers using actual rule IDs from search results, remove any made-up IDs, and test accuracy through evaluations.

module 6 - We run an automated evaluation suite (evals/test_evals.py) against scenarios in scenarios.yaml, checking both tool-call sequences and deterministic outcome assertions using recorded model fixtures. On our eval report, the system passed X/Y scenarios (or 100% pass rate—plug in your exact score from your terminal output), verifying that policy rules and refusals work reliably before any deployment.

3. 
module 3a - The agent isn't allowed to view others' claims, handle unverified requests, loop infinitely, decide claim outcomes, or approve things alone. It’s enforced directly in code—not just prompts—by removing the employee-ID input, blocking bad requests before the AI runs, capping tool use at 4 calls, keeping decision logic in code, and requiring manager sign-off.

module 3b - The agent cannot access other employees' data, process unauthenticated inputs, or loop infinitely, and this is enforced directly in Python rather than through prompts. For example, guard.py blocks invalid requests like "e012" before the AI is ever called, and the claims tool strips the employee-ID parameter completely.

module 5 - The agent isn't allowed to approve or pay out high-risk claims on its own, as human sign-off is required for out-of-policy items. Instead, it pauses the workflow and generates an HMAC-signed approval link (links.py) that only a manager can use to authorize the payout.

module 4 - The LLM is strictly prohibited from deciding whether an expense claim passes or fails, because LLMs can be inconsistent on math and rule boundaries. Instead, the model only extracts fields from the receipt, while deterministic Python code in claim_decision.py evaluates the policy rules and locks in the final verdict.

4. 
module 1 - The system retries three times with increasing delays. If all attempts fail, it apologises and returns an error. A Wi-Fi check confirms connectivity.

5. 
module 1 - Data privacy: Only synthetic data is sent to the model. API keys stay in .env, and the asker is never extracted from the message itself.

6. 
module 2 - We use vector similarity with top-k search to find relevant rules, and sets to quickly check whether rule IDs are valid.

module 4 - The system uses a Python set of (vendor, date) tuples to detect duplicate receipts in 
𝑂(1)
O(1) lookup time, as demonstrated in the four_ways.py benchmark. Using a hash-based set ensures instant duplicate checks without scanning the entire claims database on every submission.

module 5 - The system relies on HMAC-SHA256 cryptographic signatures for tamper-proof approval links and a guarded SQL UPDATE (WHERE status = 'pending') in approvals.py. This guarantees link authenticity and prevents race conditions or double-approvals if a manager clicks the link twice.

7. 
module 1 - Cost and latency: Each response's token usage and execution time are tracked. LangSmith helps monitor costs. 

module 6 - According to our module 6 eval report (model_mode.py), a single query averages ~$0.0006 per call in token costs and takes roughly 3-4s end-to-end. Caching the handbook index and capping agent tool loops keeps latency predictable and prevents runaway API spend.

8. 
module 1 - I worked module by module, implementing the assigned features and testing them along the way. Git tags mark the completed stages, while Kiro's guide-history records its recommendations and development guidance.

I used Kiro for assistance but reviewed its suggestions rather than blindly accepting them. For example, I rejected rewriting Git history to remove the large model file because it risked disrupting teammates; keeping history intact and distributing the model separately was safer.
