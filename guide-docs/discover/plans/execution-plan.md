# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This includes:
- A Pydantic input model with no fields (to prevent the AI model from passing arguments)
- The tool function decorated with `@mcp.tool()`
- Logic to read the asker from request metadata
- Logic to read and filter expense_claims.csv
- Sorting by submitted_on date descending
- Error handling for missing asker

## Order of Work

1. **Add the input model** - Create `GetMyExpenseClaimsInput(BaseModel)` with no field definitions, following the pattern of `SearchHandbookInput`.

2. **Add the tool function** - Write `get_my_expense_claims()` with:
   - The `@mcp.tool()` decorator
   - A Context parameter to access request metadata
   - A docstring describing what it returns for the AI model
   - Code to read the asker from `ctx.request_context.meta.asker_id`
   - Error raising if asker is None
   - CSV reading with `csv.DictReader`
   - Filtering by employee_id
   - Sorting by submitted_on descending
   - JSON serialization of the result

3. **Test the tool** - Run the locked tests and the tools_check.py script to verify it works.

## Tests to Write

No new test files needed. The module provides `tests/test_module3a.py` (locked, do not change). These tests verify:
- The tool exists
- An employee sees only their own claims
- Claims are sorted newest first
- Each claim has the required fields
- The tool accepts no inputs
- Calls without an asker are refused
- Unknown employees get an empty list

## What We Will Not Do

- Change `mcp_runtime.py` - it already passes the asker correctly
- Change `tests/test_module3a.py` - it's locked
- Change `data/expense_claims.csv` or `data/employees.csv` - they're given data
- Add caching - the file is small, reading it each time is simple and correct
- Add pandas dependency - csv.DictReader is sufficient
- Build the agent that decides when to call this tool - that's module 3b
- Add validation of employee existence - returning an empty list for unknown employees is the correct behavior
