# Requirements - Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources so the Finance team can audit every answer.

## Functional Requirements

### FR1: Parse handbook into searchable rules
Split the Finance handbook into 12 individual rule passages, one per rule. Each passage contains:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's title (e.g., "Meals")
- **text**: The rule's content from the end of its heading to the start of the next rule heading
- **full_content**: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test**: `split_into_rules()` returns exactly 12 rules. Each rule has all four fields. FIN-001's text contains "2,500" but not "FIN-003" (proving it stops at the next rule).

### FR2: Find semantically similar rules
Given a question, return the 5 most relevant handbook rules using vector similarity search. Each result includes the rule's metadata and a similarity score from 0 (unrelated) to 1 (identical meaning).

**How it works**: The question becomes a vector (embedding), Chroma finds the closest rule vectors using cosine similarity, and we convert distances to scores: score = 1 - distance, clamped to [0, 1].

**Test**: Asking "What is my meal limit?" returns passages with FIN-001 as the top result (score > 0.99 when the fake embedder points directly at it). All scores are between 0 and 1, ordered best-first.

### FR3: Cite only verified sources
Extract rule IDs that Gemini mentions in its reply, keeping only those that the search actually found. Return them in first-mention order, deduplicated.

**Why**: Prevents showing hallucinated rules (like FIN-099) as authoritative sources. The Finance team must trust that every cited rule is real.

**Test**: If the search found FIN-001 and FIN-003, but Gemini's reply mentions "FIN-001, FIN-099, and FIN-001 again", return only ["FIN-001"]. FIN-099 is filtered out because the search never found it.

## Guardrails

### G1: No invented rule IDs in sources
**What must never happen**: A rule ID that the search didn't find appears in the response's citations list.

**How the code enforces it**: `found_rule_ids()` uses regex to find all rule IDs in the reply text, then filters the list to include only IDs present in the passages list. The handler only shows citations for IDs in this filtered list.

**Test**: When Gemini replies "Your limit is ₹2,500 (FIN-001). See also FIN-099" and the search found FIN-001 and FIN-011, the citations list contains only FIN-001. FIN-099 is absent even though Gemini mentioned it.

### G2: Preserve handbook structure exactly
**What must never happen**: Rules are merged, split incorrectly, or omitted during parsing.

**How the code enforces it**: `split_into_rules()` uses the given `RULE_ID_PATTERN` regex to find rule headings, then slices text between consecutive matches. Every match becomes exactly one passage.

**Test**: The handbook has 12 rules (counted by grep), and `split_into_rules()` returns exactly 12 passages.

### G3: Score accuracy
**What must never happen**: Scores outside [0, 1] or best matches ranked below worse matches.

**How the code enforces it**: The score calculation is `max(0, min(1, 1 - distance))`, ensuring bounds. Chroma's `.query()` returns results ordered by distance (ascending), which translates to scores in descending order.

**Test**: All scores in search results are in [0, 1]. The list is ordered best-first (descending scores).

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Parsing | `test_the_handbook_splits_into_its_12_rules()`, `test_each_rule_has_its_id_title_and_text()` check structure and content |
| FR2: Search | `test_the_closest_rule_comes_first()`, `test_passages_are_best_first_with_all_their_fields()` verify ordering and scores |
| FR3: Filtering | `test_only_rule_ids_the_search_found_are_kept()`, `test_a_made_up_rule_is_never_shown_as_a_source()` check the filter |
| G1: No hallucinations | `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 is not cited |
| G2: Structure | `test_the_handbook_splits_into_its_12_rules()` counts rules; content test checks boundaries |
| G3: Scores | `test_passages_are_best_first_with_all_their_fields()` validates range and ordering |

