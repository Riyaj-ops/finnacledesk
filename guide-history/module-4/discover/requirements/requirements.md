# Requirements: Module 4 — Deciding a claim in code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or send a claim to manager review using three financial rules. The decision must be made in pure Python code with no AI call, no file access, no database query, and no system clock, so it cannot be fooled or talked into approving an invalid claim.

## Functional requirements

**FR1: Check the meal limit (FIN-001)**  
The claim amount must be at or below the meal limit for the employee's grade. The limits are in `rules["meal_limit"]`: grade "1" is ₹1,500, grade "2" is ₹2,000, grade "3" is ₹2,500. A claim at exactly the limit passes. A claim one rupee over goes to manager review. If the grade has no limit defined, the claim goes to manager review (we don't know if the amount is acceptable).

**FR2: Check the 30-day deadline (FIN-003)**  
The expense date must be at most 30 calendar days before the submission date (`today`). A claim 30 days old passes; 31 days old is refused. Compare the dates as `datetime.date` objects, not as text.

**FR3: Check for duplicates (FIN-008)**  
Refuse a claim if the employee has already filed one with the same vendor and expense date. Vendors match when normalized: convert to uppercase and collapse multiple spaces into one, so "Cafe  Aroma" matches "CAFE AROMA". Build a set of (normalized_vendor, expense_date) pairs once from `earlier_claims`, so each duplicate check is a single lookup.

**FR4: Run all three checks and decide**  
Always run all three checks and return them in the result, even if one or more fail. The decision logic:
- If FIN-008 fails (duplicate), refuse with decided_by "FIN-008"
- Else if FIN-003 fails (deadline), refuse with decided_by "FIN-003"
- Else if all three checks pass, approve with decided_by "AUTO-001"
- Otherwise (FIN-001 failed or no limit for the grade), manager_review with decided_by ""

**FR5: Return structured result**  
Return a dict with three keys:
- `"decision"`: "approved", "refused", or "manager_review"
- `"decided_by"`: the rule ID that made the decision (FIN-008, FIN-003, AUTO-001, or "" for manager_review)
- `"checks"`: a list of three dicts, one for each rule in order (FIN-001, FIN-003, FIN-008), each with:
  - `"rule_id"`: the rule's ID
  - `"name"`: a short name for the rule
  - `"checked"`: a readable phrase saying what was compared, e.g. "₹2,500 against limit ₹2,500 for grade 3"
  - `"passed"`: True or False

## Guardrails

**G1: No external dependencies**  
`decide_claim()` must not call an AI model, read a file, query a database, or check the system clock. Everything it needs arrives as arguments. This makes the function easy to test and impossible to fool with prompt injection or malicious receipt text.

**G2: Fail safe**  
Anything not clearly acceptable goes to manager_review, never to automatic approval. For example: amount over the limit, no limit known for the grade, or any unexpected data shape.

**G3: Duplicate detection is robust**  
Normalize vendor names so small differences in formatting (capitals, extra spaces) don't let duplicates through. The normalization is deterministic: the same vendor string always produces the same normalized form.

**G4: Date comparison is type-safe**  
Dates are compared as `datetime.date` objects, not as strings, so the age calculation is correct regardless of the day, month, or year. Parse `expense_date` from "YYYY-MM-DD" format once at the start of the function.

## How each requirement will be tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`
- **FR4 (decision priority):** `test_a_duplicate_wins_over_the_deadline` (duplicate takes precedence), `test_a_claim_that_passes_all_three_rules_is_approved`
- **FR5 (structured result):** `test_each_check_says_what_was_compared` (every check has "checked" and "passed")

The module's integration test will file a receipt through the full workflow (`uv run ask.py --receipt receipts/RC-14.png --as E012`, then confirm with "Yes, file it") and verify it is approved automatically.
