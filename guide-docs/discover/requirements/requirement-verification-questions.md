# Requirements Verification Questions - Module 2

## Questions

### 1. Rule text boundaries
When splitting the handbook, should a rule's text include everything from after its heading up to (but not including) the next rule heading, or should it stop at any heading (including section headings like "## Expense rules")?

**Options:**
A. Stop at any heading (##, ###)
B. Stop only at the next rule heading (###)
C. Run to the end if it's the last rule
D. Other (please describe)

**Recommended:** B - Stop only at the next rule heading, and run to end for the last rule. The section headings are organizational but the rule text should include everything that explains that rule until the next rule starts.

**Reason:** The handbook structure shows rules under section headings. Each rule's context includes everything between its heading and the next rule.

[Answer]:

### 2. Score calculation edge cases
If Chroma returns a cosine distance greater than 1 or negative (which shouldn't happen but could due to numerical errors), should we clamp the score to [0, 1]?

**Options:**
A. Yes, use max(0, min(1, 1 - distance))
B. No, trust Chroma's output exactly
C. Raise an error if out of bounds
D. Other (please describe)

**Recommended:** A - Clamp to [0, 1] for safety.

**Reason:** The requirement says "kept between 0 and 1" which implies defensive bounds checking.

[Answer]:

### 3. Rule ID matching in replies
When extracting rule IDs from Gemini's reply, should we match case-insensitively (fin-001 matches FIN-001)?

**Options:**
A. Yes, case-insensitive matching
B. No, exact case match only (FIN-001 not fin-001)
C. Normalize to uppercase before comparing
D. Other (please describe)

**Recommended:** B - Exact case match. The handbook uses uppercase consistently and Gemini should follow that format.

**Reason:** The RULE_ID pattern is `[A-Z]+-\d{3}` requiring uppercase, and the handbook is consistent. Gemini should cite correctly.

[Answer]:

### 4. Duplicate rule IDs in reply
If Gemini mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y"), should it appear once or multiple times in found_rule_ids()?

**Options:**
A. Return each ID only once (deduplicated)
B. Return each occurrence
C. Return once, in first-mention order
D. Other (please describe)

**Recommended:** C - Return each rule ID only once, in the order first mentioned.

**Reason:** The requirement says "in the order the reply first names them" - "first" implies deduplication.

[Answer]:

### 5. Passage ordering
When passages have identical scores, what determines their order?

**Options:**
A. Preserve Chroma's order (likely by insertion/ID order)
B. Sort by rule_id alphabetically as a tiebreaker
C. Doesn't matter, any stable order is fine
D. Other (please describe)

**Recommended:** A - Trust Chroma's ordering as returned.

**Reason:** Chroma has internal tiebreaking logic, and the requirement only specifies "best first" by score.

[Answer]:

### 6. Empty or whitespace-only rule text
If a rule heading is followed immediately by another heading (yielding empty text after stripping), should we include that rule or skip it?

**Options:**
A. Include it with empty text
B. Skip rules with no meaningful text
C. Raise an error (indicates bad handbook structure)
D. Other (please describe)

**Recommended:** A - Include it. The handbook structure should be preserved as-is.

**Reason:** The requirement says "one passage per rule" without exceptions, and the tests expect 12 rules.

[Answer]:

## Assumptions

1. **RULE_ID_PATTERN is authoritative**: The given regex `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` correctly identifies all rule headings. We won't try to find rules that don't match this pattern.

2. **Handbook structure is clean after cleaning**: The `clean_markdown()` function has already removed Google Docs artifacts, so we can rely on consistent heading formats.

3. **Chroma collection configuration**: The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`), so Chroma returns cosine distances in the `distances` field of query results.

4. **TOP_K is sufficient**: The constant TOP_K=5 provides enough passages for Gemini to answer questions. We won't add logic to fetch more.

5. **Rule ID format is stable**: All rule IDs follow the pattern `[A-Z]+-\d{3}` (letters, hyphen, three digits). The handbook won't have variations like `FIN-1` or `FIN-0001`.

6. **No partial rule IDs**: We won't match substrings like "FIN-00" or "IN-001" - only complete, properly formatted rule IDs.

7. **Search always returns results**: Even if the question is unrelated to finance, Chroma will return the TOP_K closest passages (which may have low scores). We won't special-case empty result sets.

8. **Full content format**: The `full_content` field should be `"{rule_id} {title}\n\n{text}"` as shown in the test, which matches how Gemini will see the rule for better embedding quality.

9. **Metadata fields**: The `source` field for all rules is "FinWorks Finance Policy" as set in build_index.py's metadata.

10. **No HTML or markdown in rule IDs**: The cleaned text won't have rule IDs wrapped in formatting that would prevent regex matching (e.g., `**FIN-001**` in the reply text, though this is unlikely after Gemini generates natural text).

