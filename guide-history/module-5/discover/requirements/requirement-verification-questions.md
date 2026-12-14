# Module 5: Requirement Verification Questions

## Questions

### Q1: Token expiry boundary
When checking if a token has expired, should a token whose expiry timestamp equals the current time (`now == expires_at`) be treated as expired or still valid?

**Options:**
- A. Expired (at or after the expiry time means expired) ✓ **Recommended**
- B. Still valid (only strictly after the expiry time means expired)
- C. Other (please describe)

**Why A:** The test `test_an_expired_link_is_refused` checks that `NOW` itself is expired, and treating exact equality as expired is the safer default.

[Answer]: A

---

### Q2: Invalid token format - partial matches
If a token has the right number of parts (four, separated by dots) but the claim ID doesn't match the pattern `EXP-\d+`, or the decision isn't "approve" or "reject", should this be treated as "invalid" or checked against the signature first?

**Options:**
- A. Return "invalid" immediately without checking the signature ✓ **Recommended**
- B. Check the signature first, then validate the format
- C. Other (please describe)

**Why A:** Failing fast on obvious format errors is more efficient and clearer. The docstring says "wrong form" is one reason for "invalid".

[Answer]:A

---

### Q3: Multiple simultaneous clicks
The "first click wins" rule uses a guarded UPDATE with `WHERE status = 'manager_review'`. If two clicks arrive at exactly the same moment, one will get `rowcount = 1` and the other `rowcount = 0`. Should both transactions commit, or should the second one roll back?

**Options:**
- A. Both commit; the second one just changes nothing ✓ **Recommended**
- B. The second one rolls back and returns an error
- C. Other (please describe)

**Why A:** The workflow says `approvals.py` owns the transaction and your code describes this in the prompt: "the second click changes nothing" suggests it's not an error, just a no-op.

[Answer]:A

---

## Assumptions

Based on the given files and tests, I'm making these assumptions unless you tell me otherwise:

1. **The secret key is always 32 bytes.** The test uses `KEY = b"k" * 32`, and `approvals.py` creates it with `secrets.token_bytes(32)`.

2. **The expiry timestamp is an integer (seconds since 1970, UTC).** The tests use plain integers like `1_800_000_000`, and the token format in the docstring shows digits only for the expiry part.

3. **Claim IDs follow the pattern `EXP-` followed by digits.** The tests and `approvals.py` use this pattern, and the regex in `approvals.py` is `(EXP-\d+)`.

4. **The decision is always lowercase "approve" or "reject".** The tests and `DECISIONS` dictionary in `approvals.py` use lowercase only.

5. **An empty or whitespace-only token should be treated as invalid.** The test `test_a_badly_formed_token_is_refused` includes an empty string.

6. **The signature is always lowercase hexadecimal.** The test `test_the_signature_is_hmac_sha256_in_hex` checks that every character is in `"0123456789abcdef"`.

Please confirm these assumptions are correct, or let me know what I should change.
