# Module 5: Code Generation Plan

## Implementation Steps

### Step 1: Implement `sign(payload, key)`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create the HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal using `.hexdigest()`

**Why this order:** This function is the foundation — both `make_token()` and `check_token()` call it.

---

### Step 2: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload by joining the three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the token: `f"{payload}.{signature}"`

**Why this order:** Now that `sign()` works, we can build tokens. This lets us test token creation before validation.

---

### Step 3: Implement `check_token(token, key, now)`
- [x] Import `re` at the top for the regex pattern
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract `claim_id`, `decision`, `expiry_str`, and `provided_sig` from parts
- [x] Use a regex to validate the claim ID matches `^EXP-\d+$`
- [x] Check the decision is either "approve" or "reject"
- [x] Check the expiry string is all digits
- [x] Check the signature is exactly 64 characters and all are hex (0-9, a-f)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert `expiry_str` to an integer
- [x] Check if `now >= expiry`; if so, return `("expired", claim_id, decision)`
- [x] Rebuild the payload from the first three parts and call `sign(payload, key)`
- [x] Compare the calculated signature with `provided_sig` using `hmac.compare_digest(calculated, provided_sig)`
- [x] If they don't match, return `("invalid", "", "")`
- [x] If everything passes, return `("ok", claim_id, decision)`

**Why this order:** With token creation working, we can now validate tokens. This completes the cryptographic piece before the database work.

**Security note:** `hmac.compare_digest` runs in constant time, so an attacker can't learn anything about the real signature by measuring how long the comparison takes.

---

### Step 4: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute an UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, "manager", claim_id)`
- [x] Get the cursor result and check `cursor.rowcount`
- [x] Return `True` if `rowcount == 1` (this click was first)
- [x] Return `False` if `rowcount == 0` (already decided or not waiting)
- [x] Do not call `conn.commit()` — `approvals.py` owns the transaction

**Why this order:** This is the last function, independent of the signature functions. The WHERE clause with both conditions ensures only the first click succeeds.

**Concurrency note:** Even if two clicks arrive simultaneously, SQLite's locking ensures only one UPDATE will match the row. The second will find `rowcount == 0`.

---

## After Implementation

Once all four functions are complete:
- Run `uv run pytest tests/test_module5.py` to verify correctness
- Run `uv run pytest` to ensure earlier modules still pass
- Run `uv run approvals.py list` to see a waiting claim with links
- Run `uv run approvals.py decide "<link>"` twice to test "first click wins"
- Run `uv run check.py` for code quality checks
