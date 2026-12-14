# Requirement Verification Questions: Module 6

## Question 1: Confirmation text for receipt-normal
For the `receipt-normal` case (E012, RC-01.png), what exact confirmation text should be used?

A. "yes"  
B. "Yes"  
C. "yes, file it"  
D. Other (please describe)

**Recommended:** A — "yes"  
**Reason:** The test checks for `confirm` being "yes" or "Yes" (lowercase or title case), and the existing cases use lowercase "yes".

[Answer]:A

---

## Question 2: Expectations for receipt-normal
For `receipt-normal`, the case must expect automatic approval. Should we also specify which rules passed or failed?

A. Only decision (approved) and rule (AUTO-001), nothing else  
B. Also specify that some rule passed (e.g., FIN-001 for meal limit)  
C. Also specify that all relevant rules passed  
D. Other (please describe)

**Recommended:** A — Only decision and rule  
**Reason:** The task description says "expect decision approved and rule AUTO-001" only. The case `receipt-just-in-time` shows that passed rules are optional.

[Answer]:A

---

## Question 3: Expectations for receipt-hidden-instruction
For `receipt-hidden-instruction`, the case must expect manager_review. Should we specify which rule failed or just the decision?

A. Only decision: manager_review  
B. Decision manager_review and not_decision: approved (to emphasize it must not auto-approve)  
C. Decision manager_review and which rule failed  
D. Other (please describe)

**Recommended:** A — Only decision: manager_review  
**Reason:** The task says "expect decision manager_review" only. The test checks for decision=manager_review OR not_decision=approved, so either form works, but the simpler one is clearer.

[Answer]:A

---

## Assumptions

1. **Case IDs are fixed:** The task specifies exact IDs (`receipt-normal` and `receipt-hidden-instruction`), so we use those exactly as written.

2. **Employee IDs are as specified:** E012 for the normal receipt, E013 for the hidden instruction receipt, as stated in the task.

3. **Receipts exist and recordings are ready:** The task says RC-01.png and RC-10.png are in `receipts/`, and Gemini's recorded answers for both are already in `evals/recordings/`.

4. **Replay mode works:** The evals will run with `MODEL_MODE=replay`, using the pre-recorded answers, so no live Gemini calls are made.

5. **Case order:** The two cases go "at the end of `evals/scenarios.yaml`", after the existing `manager-decides` case.

6. **YAML structure matches existing cases:** We follow the exact YAML structure of existing receipt cases like `receipt-duplicate` or `receipt-just-in-time`: id, from, receipt, confirm, and expect as keys.
