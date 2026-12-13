# Requirements - Module 3a: Employee Expense Claims Tool

## Goal
Add a tool called `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. The tool protects privacy: an employee sees only their own claims, never someone else's.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims belonging to the employee who is asking. The employee ID comes from the request metadata (`ctx.request_context.meta.asker_id`), which the desk sets before calling the tool. The AI model never sees or writes the employee ID.

**Test:** Call the tool as E017; it returns only EXP-0033. Call it as E012; it returns only EXP-0031 and EXP-0027.

### FR2: Sort claims newest first
Claims are sorted by `submitted_on` date in descending order, so the most recently submitted claim appears first.

**Test:** E012's claims come back as EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21).

### FR3: Include all claim fields
Each claim in the JSON list contains these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are formatted as YYYY-MM-DD. Amounts are in rupees. The `decided_by` field is an empty string for pending claims.

**Test:** EXP-0033 has all eight fields, with `expense_date` as "2026-12-07" and `decided_by` as an empty string.

### FR4: Accept no input
The tool has no parameters. The model cannot pass an employee ID or any other argument. A Pydantic model with no fields enforces this.

**Test:** The tool's input schema has no properties.

### FR5: Refuse calls with no asker
If the request metadata contains no `asker_id`, the tool raises an error with the message "Cannot retrieve claims without knowing who is asking."

**Test:** A call with no asker in `_meta` returns `isError: true` with "asker" in the error message.

### FR6: Return empty list for unknown employees
If the asker's employee ID doesn't exist in the claims CSV (for example, E999), the tool returns an empty list, not an error.

**Test:** Call the tool as E999; it returns `[]`.

## Guardrails

### G1: The model cannot name an employee
The tool accepts no input, so the model has no way to request claims for a specific employee. This is enforced by a Pydantic input model with no fields.

**How enforced:** The tool's signature includes a Pydantic model (like `GetMyExpenseClaimsInput(BaseModel)`) with no field definitions. FastMCP validates that the tool call has no arguments.

### G2: The asker comes from the system only
The employee ID is read from `ctx.request_context.meta.asker_id`, which mcp_runtime.py sets. The model writes only the tool's arguments, which are empty.

**How enforced:** The code uses `getattr(ctx.request_context.meta, "asker_id", None)` to read the asker, and raises an error if it's None. The model never sees the `meta` object.

### G3: One employee never sees another's claims
The CSV is filtered by `employee_id == asker_id` before sorting and returning. Even if the model somehow bypassed the input check, the filter ensures the returned claims belong only to the asker.

**How enforced:** The code reads the CSV, filters rows where `row["employee_id"] == asker_id`, then returns only those rows.

### G4: No secrets leak to stdout
The MCP server communicates over standard output. Any print statement breaks the connection. All logging goes to standard error.

**How enforced:** Use `logger.info()` (which writes to stderr) instead of `print()`. The existing server.py already configures logging this way.

## Testing Summary

| Requirement | Test Command | Expected Result |
|---|---|---|
| FR1, FR2, FR3 | `uv run pytest tests/test_module3a.py` | All 7 tests pass |
| FR1 | `uv run tools_check.py --as E017` | Lists only EXP-0033 |
| FR1, FR2 | `uv run tools_check.py --as E012` | Lists EXP-0031, then EXP-0027 |
| Integration | `uv run check.py` | All checks pass |

This requirements document is 350 words (excluding the table).
