# Requirement Verification Questions - Module 2

## Question 1: Handling malformed handbook entries
If the handbook has text before the first rule heading (like the introduction section), or text after the last rule, what should `split_into_rules()` do?

**A.** Skip any text before the first rule heading and after the last rule (only return the 12 rules between headings).  
**B.** Include the introduction as rule_id="INTRO" and anything after the last rule as rule_id="APPENDIX".  
**C.** Fail with an error if there's unexpected text.  
**D.** Other (please describe):

**Recommended:** A — the handbook has an introduction section that is not a rule, and we should only index the 12 actual rules.

**Assumption:** The handbook format is stable (headings always match the pattern), and we only index sections with valid rule IDs.

[Answer]: A

---

## Question 2: Score boundary enforcement
When converting Chroma's cosine distance to a score (1 - distance), should we clamp negative scores to 0.0?

**A.** Yes, clamp: `max(0.0, 1.0 - distance)` to guarantee scores are always between 0 and 1.  
**B.** No, trust that cosine distance from Chroma is always between 0 and 1, so 1 - distance is naturally in range.  
**C.** Clamp both ends: `max(0.0, min(1.0, 1.0 - distance))` for extra safety.  
**D.** Other (please describe):

**Recommended:** A — defensive programming ensures the score is always in the promised 0-1 range, even if Chroma's output is unexpected.

**Assumption:** Scores are only used for display and comparison; a score of 0.0 means "not similar at all."

[Answer]: A

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply in `found_rule_ids()`, should we preserve multiple mentions of the same ID?

**A.** No, return each ID only once, in the order it first appears in the reply.  
**B.** Yes, return all mentions, so if the reply says "FIN-001... and FIN-001 again", FIN-001 appears twice in the result.  
**C.** Return each ID once, but sorted by how many times the reply mentions it (most frequent first).  
**D.** Other (please describe):

**Recommended:** A — the desk shows sources as a list, so each rule should appear once. The order matters because the first-mentioned rule is likely the most relevant to the user.

**Assumption:** The UI displays sources as a de-duplicated list.

[Answer]: A

---

## Question 4: Empty search results
If the handbook index is empty or the search returns no results (edge case), what should `search()` return?

**A.** An empty list `[]`.  
**B.** Raise an exception so the caller knows something is wrong.  
**C.** Return a placeholder passage with rule_id="NONE" and a message.  
**D.** Other (please describe):

**Recommended:** A — `handler.py` already checks `if passages:` and handles both cases (passages found or not). An empty list fits that pattern cleanly.

**Assumption:** The index is built correctly before search is called; this is an edge case only.

[Answer]: A

---

## Question 5: Text trimming in split_into_rules
Should each rule's `text` field have leading/trailing whitespace stripped?

**A.** Yes, strip whitespace from the text field so rules are clean and consistent.  
**B.** No, keep the original spacing exactly as it appears in the handbook.  
**C.** Strip blank lines but preserve indentation (for lists and structure).  
**D.** Other (please describe):

**Recommended:** A — clean text is easier to display and embed, and the handbook's spacing is from Google Docs export, not meaningful structure.

**Assumption:** Whitespace in the handbook is not semantically important.

[Answer]: A

---

## Question 6: Case sensitivity in found_rule_ids
Should rule ID extraction be case-sensitive?

**A.** Yes, only match uppercase rule IDs like `FIN-001`, not `fin-001` or `Fin-001`.  
**B.** No, match any case variant and normalize to uppercase in the output.  
**C.** Match any case but preserve the case as written in the reply.  
**D.** Other (please describe):

**Recommended:** A — the handbook and test use uppercase consistently (the RULE_ID pattern is `[A-Z]+-\d{3}`), and Gemini's replies will follow that format because the passages it sees use uppercase.

**Assumption:** Gemini will cite rule IDs in the same case as they appear in the handbook passages (uppercase).

[Answer]: A
