# Module 5 Requirements: Signed Links and First Click Wins

## Goal
Enable the manager to decide claims through signed Approve and Reject links that cannot be forged, and ensure only the first decision is recorded even if the manager clicks multiple times.

## Functional Requirements

### FR1: Generate a signed token
`make_token(claim_id, decision, expires_at, key)` creates a token with four parts separated by dots: the claim ID, the decision ("approve" or "reject"), the expiry timestamp (seconds since 1970, UTC), and an HMAC-SHA256 signature (64 lowercase hexadecimal characters) over the first three parts.

**Test:** The test `test_a_good_link_works` calls `make_token` and checks the token starts with the claim ID and decision, has three dots, and is accepted by `check_token`.

---

### FR2: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 of the payload (UTF-8 encoded) with the given key, as 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex` calls `sign` with known inputs and checks the exact signature value, confirms different inputs produce different signatures, and verifies every character is 0-9 or a-f.

---

### FR3: Validate a token
`check_token(token, key, now)` returns a tuple `(outcome, claim_id, decision)`:
- **"invalid"** (with empty strings for claim ID and decision) if the token's form is wrong (not four dot-separated parts; claim ID doesn't match `EXP-\d+`; decision isn't "approve" or "reject"; expiry isn't digits; signature isn't 64 hex characters) or the signature doesn't match.
- **"expired"** (with the token's claim ID and decision) if the current time `now` is at or after the expiry timestamp.
- **"ok"** (with the token's claim ID and decision) if the token is well-formed, the signature matches, and the expiry hasn't passed.

Signatures are compared with `hmac.compare_digest`, never with `==`, so the comparison time doesn't reveal how many characters matched (timing-attack protection).

**Test:** The tests `test_a_good_link_works`, `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`, and `test_an_expired_link_is_refused` together cover all three outcomes.

---

### FR4: Record the first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"`, but only if the claim's status is still `"manager_review"`. It returns `True` if this click was first (a row was updated) and `False` if the claim was already decided (no rows matched).

The function uses one SQL UPDATE with a WHERE clause that includes both `claim_id = ?` and `status = 'manager_review'`. The row count after the UPDATE tells whether this was the first click. The function does not commit; `approvals.py` runs it inside a transaction it owns.

**Test:** The tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify the guarded update behavior.

---

## Guardrails

### G1: Links cannot be forged
A link's signature is HMAC-SHA256, made with a secret key that never leaves `approvals.py` and is stored in `data/approval.key` (which is in `.gitignore`). Changing any character in the claim ID, decision, or expiry breaks the signature. Even if someone guesses part of the token's structure, they cannot create a valid signature without the key.

**How enforced:** `check_token` recalculates the signature and compares it with `hmac.compare_digest`. A mismatch returns "invalid".

**Test:** The tests `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` confirm altered or wrongly-signed tokens are rejected.

---

### G2: Only the first decision counts
If the manager clicks twice (Approve twice, or Approve then Reject), or if two requests arrive at the same moment, the database UPDATE succeeds for only the first one. The WHERE clause includes `status = 'manager_review'`, so the second click finds no matching row and changes nothing.

**How enforced:** `record_decision` uses a guarded UPDATE whose row count reveals whether a row was changed. No separate read-then-write, which would allow a race condition.

**Test:** The test `test_a_second_click_changes_nothing` calls `record_decision` twice and confirms the second call returns `False` and the status is unchanged.

---

### G3: The secret key never leaks
The key is never printed, logged, or committed to version control. It lives only in memory and in `data/approval.key`.

**How enforced:** The module's rules forbid printing or logging the key, and `.gitignore` already excludes `data/approval.key`. The Finish checklist includes a grep for keys in staged files.

**Test:** Manual check at Finish: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing, and `git check-ignore data/approval.key` prints the path.

---

## Success Criteria

1. `uv run pytest tests/test_module5.py` passes all tests.
2. `uv run pytest` passes every test from earlier modules.
3. `uv run approvals.py list` shows a waiting claim with Approve and Reject links.
4. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved"; running it again prints "Decision already recorded".
5. `uv run check.py` passes all checks.
