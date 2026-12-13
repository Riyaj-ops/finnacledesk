# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add the `GetMyExpenseClaimsInput` Pydantic model
  - Define `class GetMyExpenseClaimsInput(BaseModel):` with no fields
  - Add a docstring: "The checked input of get_my_expense_claims (empty: the tool accepts no arguments)."
  - Place it after the `SearchHandbookInput` model

- [x] **Step 2:** Add the `get_my_expense_claims` tool function
  - Add the `@mcp.tool()` decorator
  - Define function signature: `get_my_expense_claims(ctx: Context) -> str:`
  - Write the docstring for the AI model:
    - State what it returns: "Get your expense claims"
    - List the fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
    - State it takes no input
    - State claims are sorted newest first by submission date
  - Read the asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
  - If asker is None, raise `ValueError("Cannot retrieve claims without knowing who is asking")`
  - Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 3:** Read and filter the CSV
  - Import `csv` at the top of the file
  - Open `data/expense_claims.csv` with `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - Use `csv.DictReader` to read rows
  - Filter rows where `row["employee_id"] == asker_id`
  - Collect filtered rows into a list

- [x] **Step 4:** Sort and return the claims
  - Sort the list by `submitted_on` in descending order (newest first)
  - Return `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 5:** Run the tests
  - Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
  - Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
  - Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 then EXP-0027
  - Run `uv run check.py` and verify all checks pass

- [x] **Step 6:** Write test report
  - Quote the real output from each test command
  - Confirm all requirements are met
