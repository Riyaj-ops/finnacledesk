# Module 5 Execution Plan

## Files to Change

### 1. `links.py`
Fill in the four functions in this order:

1. **`sign(payload, key)`** — The HMAC-SHA256 signature function. This is the foundation: the other functions call it.
   
2. **`make_token(claim_id, decision, expires_at, key)`** — Builds the token by joining the three parts with dots, calling `sign()` on them, and appending the signature.

3. **`check_token(token, key, now)`** — Validates the token's form (four parts, correct patterns), recalculates the signature using `sign()`, compares it with `hmac.compare_digest`, checks the expiry, and returns the outcome tuple.

4. **`record_decision(conn, claim_id, new_status)`** — Runs the guarded UPDATE and returns whether a row was changed.

**No other files change.** The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain as they are.

---

## Tests to Run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` after all four functions are complete. This tests:
- The signature format and correctness
- Token creation and validation
- Rejection of altered, badly-formed, wrongly-signed, and expired tokens
- The "first click wins" behavior

### Earlier modules' tests
Run `uv run pytest` to confirm nothing broke in Modules 1-4.

### Terminal commands
1. `uv run approvals.py list` — Should show at least one claim (RC-10 from Module 4) with Approve and Reject links.
2. `uv run approvals.py decide "<approve link>"` — Should print "Decision recorded: approved".
3. Run the same decide command again — Should print "Decision already recorded".

### Code quality
Run `uv run check.py` to verify formatting, type hints, and linting rules.

---

## What This Plan Will Not Do

- **No changes to the given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked.
- **No web pages or routes:** The pages already exist in `approval_pages.py`.
- **No database schema changes:** The tables and columns are already set up.
- **No logging or key management:** `approvals.py` handles loading and storing the key.
- **No extra features:** Just the four functions as specified. Any suggestions for improvements will come at the Finish stage.
