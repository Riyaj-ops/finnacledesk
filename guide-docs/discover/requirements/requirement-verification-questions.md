# Requirements Verification Questions - Module 3a

## Question 1: Error message wording
When a call comes with no asker in the request metadata, what should the error message say?

**Options:**
A. "Missing asker_id in request metadata"
B. "Authentication required: no asker provided"
C. "Cannot retrieve claims without knowing who is asking"
D. Other (please describe)

**Recommended:** C - it explains the problem in plain language for a student learning about tool design.

[Answer]:

---

## Question 2: Unknown employee handling
When the asker is provided but doesn't exist in employees.csv (like E999), should the tool:

**Options:**
A. Return an empty list (no claims)
B. Raise an error saying the employee doesn't exist
C. Return None
D. Other (please describe)

**Recommended:** A - the test expects an empty list, and "no claims found" is a valid result.

[Answer]:

---

## Question 3: Date field handling
The CSV has `expense_date` and `submitted_on`. Should the tool return:

**Options:**
A. Both fields, formatted as YYYY-MM-DD
B. Only expense_date, since that's when the expense occurred
C. Both fields, with submitted_on renamed to something clearer
D. Other (please describe)

**Recommended:** A - both dates matter (when the expense happened and when it was filed), and the test checks for both.

[Answer]:

---

## Question 4: Decided_by field
The CSV has a `decided_by` field that's empty for pending claims. Should the tool:

**Options:**
A. Include it, with empty string for pending claims
B. Include it only when it has a value (omit the key for pending)
C. Rename it to something clearer like "approver_id"
D. Other (please describe)

**Recommended:** A - keep all fields from the CSV for consistency, and an empty string is clearer than a missing key.

[Answer]:

---

## Question 5: CSV reading approach
How should the tool read expense_claims.csv?

**Options:**
A. Use Python's csv.DictReader (standard library, simple)
B. Use pandas (more powerful but adds a dependency)
C. Read the whole file once at startup and cache it in memory
D. Other (please describe)

**Recommended:** A - csv.DictReader is built-in, simple, and the file is small. No need for pandas.

[Answer]:

---

## Question 6: Logging detail
When the tool is called, what should it log to stderr?

**Options:**
A. Just "get_my_expense_claims called by {asker_id}"
B. The asker and the number of claims returned
C. The asker, number of claims, and the claim IDs
D. Other (please describe)

**Recommended:** A - matches the pattern in search_handbook, and claim details are sensitive.

[Answer]:

---

## Assumptions

1. **CSV file location:** The expense_claims.csv and employees.csv files are in the `data/` folder relative to the server's working directory (confirmed by reading the existing code).

2. **Field names match CSV headers:** The tool will return JSON with keys that match the CSV column names exactly: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Amount is in rupees:** The description will state amounts are in rupees (the currency is implied by the FinWorks company context).

4. **Sort order:** "Newest first" means sorted by `submitted_on` date descending (most recent submission at the top). If two claims have the same submission date, their order doesn't matter.

5. **No authentication beyond asker_id:** The tool trusts that mcp_runtime.py has already authenticated the asker. The tool only checks that an asker_id was provided.

Please review these questions and assumptions. Answer each question by writing A, B, C, D, or your own text after `[Answer]:`.
