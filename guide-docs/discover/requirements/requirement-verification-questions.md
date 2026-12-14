# Requirements Verification Questions - Module 6

## Question 1: Case placement in scenarios.yaml
Where exactly should the two new cases be added in `evals/scenarios.yaml`?

[Answer]: B - After the manager-decides case at the very end of the file


## Question 2: The "expect" structure for receipt-normal
For the `receipt-normal` case (RC-01.png, expecting approval by AUTO-001), should we also specify which rules it passed?

[Answer]: A - Just specify decision: approved and rule: AUTO-001


## Question 3: Case for hidden instruction
For `receipt-hidden-instruction`, should the expect section use "decision: manager_review" or "not_decision: approved"?

[Answer]: A - Use "decision: manager_review" to be explicit


## Assumptions

1. **Recordings exist**: The task states that "the answers Gemini gives for both are already recorded" in `evals/recordings/`, so we won't need to run MODEL_MODE=record.

2. **Confirm text**: Following the pattern of existing receipt cases, we'll use `confirm: "yes"` exactly as shown in the task specification.

3. **Employee IDs**: 
   - E012 for the normal receipt (consistent with meal-limit and other E012 cases)
   - E013 for the hidden instruction receipt (as specified in the task)

4. **Receipt filenames**: We'll use exactly "RC-01.png" and "RC-10.png" as specified in the task.

5. **Case IDs**: We'll use exactly `receipt-normal` and `receipt-hidden-instruction` as the task requires these exact IDs.

6. **No YAML syntax changes**: We'll match the existing indentation (2 spaces) and structure exactly.
