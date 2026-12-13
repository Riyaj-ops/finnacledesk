# Requirement verification questions: Module 4

## Q1: Date comparison for the 30-day deadline

The deadline check (FIN-003) must compare dates, not text. The claim's `expense_date` arrives as a string "YYYY-MM-DD". Should I:

A. Parse it to a date object once at the start of `decide_claim()` (recommended)  
B. Parse it only when needed for the FIN-003 check  
C. Keep it as a string and subtract the strings  
D. Other (please describe)

**Recommendation:** A — Parse once at the start, so the code is clear and we catch any malformed date early.

[Answer]:A
---

## Q2: Vendor normalization for duplicate detection

To match vendors ignoring capitals and spaces (so "Cafe  Aroma" matches "CAFE AROMA"), should I:

A. Normalize to uppercase and collapse multiple spaces to one (recommended)  
B. Normalize to lowercase and collapse multiple spaces to one  
C. Remove all spaces entirely  
D. Other (please describe)

**Recommendation:** A — Uppercase is traditional for normalization, and collapsing spaces keeps "Cafe Aroma" distinct from "CafeAroma" if that matters.

[Answer]:A

---

## Q3: What "checked" should say for each rule

Each check needs a "checked" field saying what was compared. Should I:

A. Write a short phrase: "₹2,500 against limit ₹2,500 for grade 3" (recommended)  
B. Write just the values: "2500 / 2500"  
C. Write a full sentence: "The claim amount of ₹2,500 was checked against the meal limit of ₹2,500 for grade 3"  
D. Other (please describe)

**Recommendation:** A — Clear and readable without being too verbose; matches the style in `claim_decision.py`.

[Answer]:A

---

## Q4: Order of checks when multiple rules fail

If a claim is both a duplicate and past the deadline, the docstring says "refused if a duplicate, else ... if past the deadline". Should the checks list:

A. Show all three checks, with FIN-008 and FIN-003 both marked failed, but decided_by is FIN-008 (recommended)  
B. Stop at the first failure and return only that check  
C. Run all checks but always use the first failure for decided_by  
D. Other (please describe)

**Recommendation:** A — The student and manager see the full picture (what else failed), but the decision uses the highest-priority failure.

[Answer]:A

---

## Q5: Handling edge cases in the checks list

If a grade has no limit in the rules dict, the claim goes to manager_review. For the FIN-001 check, should "checked" say:

A. "No limit defined for grade X" and passed=False (recommended)  
B. "No limit defined for grade X" and passed=True, with the manager_review decision coming from the overall logic  
C. Skip the FIN-001 check entirely  
D. Other (please describe)

**Recommendation:** A — The check failed (we don't know if the amount is acceptable), which is why it goes to manager_review.

[Answer]:A

---

## Assumptions

1. **The rules dict is always well-formed:** `rules["meal_limit"]` is a dict of grade strings to floats, and `rules["max_age_days"]` is an integer.

2. **Earlier claims are well-formed:** each has "vendor" (a string) and "expense_date" (a string "YYYY-MM-DD").

3. **The claim's amount is a number:** it may arrive as int or float, and I'll treat both the same way.

4. **A claim exactly 30 days old passes:** the docstring says "30 days passes, 31 fails", meaning age <= 30 passes.

5. **Empty or whitespace-only vendor names are possible but rare:** I'll normalize them (they become "") and treat two empty-vendor claims on the same date as duplicates.

6. **Grades are compared as strings:** grade "3" is not the same as grade 3 (integer). The rules dict has string keys.
