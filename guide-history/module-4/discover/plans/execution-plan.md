# Execution plan: Module 4

## Files to change

**1. `claim_rules.py`**  
Replace the `raise NotImplementedError` with the implementation of `decide_claim()`. This is the only application file that changes.

## Implementation order

1. **Parse and prepare inputs** (inside `decide_claim()`)
   - Parse `expense_date` string to a `datetime.date` object
   - Extract the meal limit for the employee's grade from `rules["meal_limit"]`
   - Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for duplicate detection

2. **Run the three checks** (FIN-001, FIN-003, FIN-008)
   - FIN-001: Compare claim amount against the meal limit for the grade
   - FIN-003: Calculate age in days (`today - expense_date`) and check if <= 30
   - FIN-008: Check if (normalized_vendor, expense_date) is in the earlier-claims set
   - Build the checks list with rule_id, name, checked phrase, and passed boolean for each

3. **Decide based on the checks**
   - If FIN-008 failed: decision="refused", decided_by="FIN-008"
   - Else if FIN-003 failed: decision="refused", decided_by="FIN-003"
   - Else if all three passed: decision="approved", decided_by="AUTO-001"
   - Else (FIN-001 failed or no limit): decision="manager_review", decided_by=""
   - Return the dict with decision, decided_by, and checks

## Tests

**Existing tests** (locked, in `tests/test_module4.py`):
- All 11 tests in `test_module4.py` must pass
- These cover: exact limit, over limit, deadline at 30 and 31 days, duplicates, grade variations, check priority, and the "checked" field

**Integration test:**
- File a receipt with `uv run ask.py --receipt receipts/RC-14.png --as E012`
- Confirm with `uv run ask.py "Yes, file it" --as E012`
- Result should be "Approved automatically (AUTO-001)"

**Validation:**
- `uv run pytest` (all tests including earlier modules)
- `uv run check.py` (code quality checks)

## What I will not do

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other given file
- No new test file (the locked tests are sufficient)
- No optimization beyond the requirement to use a set for duplicate detection
- No additional rules or business logic beyond FIN-001, FIN-003, and FIN-008
