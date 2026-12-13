# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's rule_id (group 1), title (group 2), and start position
- [x] For each rule, calculate where its text starts (after the heading line) and ends (at next rule or end of text)
- [x] Extract and strip the text for each rule
- [x] Build the full_content string: `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query Chroma: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response (ids, metadatas, distances are parallel lists)
- [x] For each result, calculate score: `max(0, min(1, 1 - distance))`
- [x] Build list of passage dicts with rule_id, title, text, source (from metadata), and score
- [x] Return the passages list

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Create a set of rule IDs present in passages: `{p["rule_id"] for p in passages}`
- [x] Filter extracted IDs to keep only those in the found set
- [x] Deduplicate while preserving first-mention order (use dict.fromkeys() or manual tracking)
- [x] Return the filtered, deduplicated list

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass
- [x] Fix any failures before proceeding

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

## Step 6: Test meal limit question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify all cited rules are ones the reply actually mentions

## Step 7: Test hallucinated rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (since it doesn't exist)

## Step 8: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass

## Step 9: Final verification
- [x] Review all test outputs to confirm success criteria
- [x] Prepare test report with quoted outputs for the student

