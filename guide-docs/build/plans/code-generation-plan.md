# Code generation plan: Module 4

## Steps

- [x] **Step 1:** Create a helper function `_normalize_vendor(vendor: str) -> str` that converts a vendor name to uppercase and collapses multiple spaces into one (e.g., "Cafe  Aroma" becomes "CAFE AROMA"). This function will be used for duplicate detection.

- [x] **Step 2:** Create a helper function `_rupees(amount: float) -> str` that formats a rupee amount for the "checked" field (e.g., 2500.0 becomes "₹2,500"). This keeps the check messages readable.

- [x] **Step 3:** In `decide_claim()`, parse the claim's `expense_date` string to a `datetime.date` object using `date.fromisoformat()`. This happens once at the start so all date comparisons are type-safe.

- [x] **Step 4:** Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims` for duplicate detection. Normalize each vendor with `_normalize_vendor()` and keep the date as a string (since `earlier_claims` has dates as strings). This set is built once and used for O(1) lookup.

- [x] **Step 5:** Implement the FIN-001 meal limit check. Look up the limit for the employee's grade in `rules["meal_limit"]`. If the grade has no limit, mark the check as failed with "checked" saying "No limit defined for grade X". If a limit exists, compare the claim amount against it and build the check dict with rule_id, name, checked phrase (formatted with `_rupees()`), and passed boolean.

- [x] **Step 6:** Implement the FIN-003 deadline check. Calculate the age in days as `(today - expense_date).days`. The check passes if age <= 30. Build the check dict with a "checked" phrase showing the expense date, the age, and the limit.

- [x] **Step 7:** Implement the FIN-008 duplicate check. Normalize the claim's vendor with `_normalize_vendor()` and check if the tuple (normalized_vendor, expense_date_string) is in the earlier-claims set. Build the check dict with a "checked" phrase showing the vendor and date.

- [x] **Step 8:** Collect the three checks into a list in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 9:** Implement the decision logic. Check the "passed" field of each rule in priority order: if FIN-008 failed, return refused/FIN-008; else if FIN-003 failed, return refused/FIN-003; else if all three passed, return approved/AUTO-001; else (FIN-001 failed or no limit) return manager_review with decided_by "".

- [x] **Step 10:** Return the result dict with keys "decision", "decided_by", and "checks".

- [x] **Step 11:** Run `uv run pytest tests/test_module4.py` to verify all 11 locked tests pass.

- [x] **Step 12:** Run `uv run pytest` to verify all tests including earlier modules still pass.

- [x] **Step 13:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the response says "Approved automatically (AUTO-001)".

- [x] **Step 14:** Run `uv run check.py` and verify every line passes.
