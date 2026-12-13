# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**What changes**: Fill the `split_into_rules(text)` function (currently raises NotImplementedError).

**How**: 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice the text from the end of the heading to the start of the next heading (or end of text for the last rule)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

**Why this file**: The indexing pipeline needs to split the handbook before embedding each rule.

### 2. `handbook_search.py` - Add `search()`
**What changes**: Fill the `search(question)` function (currently raises NotImplementedError).

**How**:
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract the results: for each index i, get id, metadata, and distance
- Calculate score as `max(0, min(1, 1 - distance))`
- Build a list of dicts with rule_id, title, text, source (from metadata), and score
- Return the list (already ordered best-first by Chroma)

**Why this file**: The handler needs to search the handbook when answering questions.

### 3. `handbook_search.py` - Add `found_rule_ids()`
**What changes**: Fill the `found_rule_ids(reply, passages)` function (currently raises NotImplementedError).

**How**:
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- Filter the extracted IDs to keep only those in the found set
- Deduplicate while preserving first-mention order (use a dict or manual loop)
- Return the filtered list

**Why this file**: The handler needs to know which citations are verified sources.

## Tests to Run

### Unit tests (run first)
```bash
uv run pytest tests/test_module2.py -v
```
Expected: All tests pass except the `@pytest.mark.live` test (which is skipped without RUN_LIVE=1)

### Integration tests (run after unit tests pass)
```bash
uv run build_index.py
```
Expected: Output ends with "Rules indexed: 12"

```bash
uv run ask.py "What is my meal limit?" --as E012
```
Expected: Reply mentions FIN-001 (Meals rule), citations list includes FIN-001

```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
Expected: Reply says the rule doesn't exist or handbook doesn't cover it, citations list is empty or has no FIN-099

```bash
uv run check.py
```
Expected: All checks pass

## What We Will Not Do

- **Not changing existing code**: The given helpers (`embed_question()`, `open_collection()`, download, embedding, storage) stay as-is
- **Not adding error handling beyond requirements**: Basic Chroma errors bubble up; we won't add retry logic or fallbacks
- **Not optimizing search parameters**: TOP_K=5 is sufficient; we won't tune the number of results
- **Not adding new features**: No query expansion, re-ranking, or passage filtering by score threshold
- **Not creating extra test files**: The existing tests are sufficient; we'll only add tests if we find gaps during implementation

## Order of Work

1. **First**: `split_into_rules()` - Foundation for everything else; can test immediately
2. **Second**: `search()` - Needed before testing the full flow
3. **Third**: `found_rule_ids()` - Final piece to prevent hallucinated citations
4. **Last**: Run all tests and integration checks

