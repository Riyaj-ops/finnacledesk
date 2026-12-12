# G.U.I.D.E. Audit Trail - Module 2

## Start, 2026-12-12T16:03:08Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read Module 1 history, existing code (handler.py, build_index.py, handbook_search.py, tests), the handbook and the checklist
**Decision:** Starting Module 2 - RAG over the handbook. Three functions to fill: split_into_rules(), search(), found_rule_ids()


## Requirements, 2026-12-12T16:12:48Z
**Student said:** "use recommended ones"
**Done:** Wrote requirements.md covering the three functions: parsing rules, semantic search with scores, and filtering hallucinated rule IDs
**Decision:** Requirements approved with recommended answers - proceeding to Execution Plan


## Requirements Approval, 2026-12-12T16:15:32Z
**Student said:** "yes"
**Done:** Requirements approved
**Decision:** Moving to Execution Plan stage


## Execution Plan Approval, 2026-12-12T16:17:26Z
**Student said:** "yes"
**Done:** Execution plan approved
**Decision:** Moving to Code Generation Plan stage


## Code Generation Plan Approval, 2026-12-12T16:18:59Z
**Student said:** "yes"
**Done:** Code generation plan approved
**Decision:** Moving to Code and Test Run stage - implementing the three functions


## Code and Test Run Complete, 2026-12-12T16:30:59Z
**Student said:** "(screenshot showing successful test runs)"
**Done:** All three functions implemented and tested. Unit tests: 6 passed, 1 skipped. build_index.py: "Rules indexed: 12". check.py: 8/8 passed. Manual testing confirmed.
**Decision:** Code and Test Run stage complete - ready for Finish


## Finish, 2026-12-12T16:31:10Z

### Module Summary
Module 2 adds retrieval-augmented generation (RAG) to FinnacleDesk. The desk now searches the Finance handbook for relevant rules before answering questions, ensuring all citations are verified sources.

### What Was Built
Three functions in two files:

1. **`split_into_rules()` in build_index.py**: Parses the handbook into 12 searchable rule passages using regex pattern matching. Each rule includes its ID, title, text, and formatted content for embedding.

2. **`search()` in handbook_search.py**: Converts questions to vectors and finds the 5 most semantically similar handbook rules using ChromaDB's cosine similarity search. Returns passages with scores from 0 to 1.

3. **`found_rule_ids()` in handbook_search.py**: Filters Gemini's citations to include only rule IDs that the search actually found, preventing hallucinated rules like FIN-099 from appearing as sources.

### How RAG Works Here
When a user asks "What is my meal limit?", the desk:
1. Embeds the question as a vector using Gemini's embedding model
2. Searches the ChromaDB index for the 5 closest handbook rules by cosine similarity
3. Passes those rules as context to Gemini
4. Extracts rule IDs from Gemini's reply and filters to keep only verified sources
5. Shows the reply with citations the Finance team can audit

The key innovation is citation control: `found_rule_ids()` ensures that only rules the search actually found can appear as sources, even if Gemini mentions made-up rule IDs.

### Test Results
- **Unit tests**: 6 passed, 1 skipped (live test requires RUN_LIVE=1)
- **Index building**: 12 rules indexed successfully
- **Meal question**: Cited FIN-001 correctly
- **Hallucination test**: FIN-099 correctly filtered out (no citation shown)
- **System checks**: 8/8 passed

### Technical Choices
- **Regex parsing**: Used `RULE_ID_PATTERN.finditer()` to find rule boundaries rather than complex markdown parsing
- **Score calculation**: `max(0, min(1, 1 - distance))` with defensive clamping handles numerical edge cases
- **Deduplication**: `dict.fromkeys()` preserves first-mention order while removing duplicate rule IDs
- **No AI in filtering**: `found_rule_ids()` uses plain regex and set operations, making it fast and deterministic

### Files Changed
- `build_index.py`: Added `split_into_rules()` (40 lines)
- `handbook_search.py`: Added `search()` (30 lines) and `found_rule_ids()` (10 lines)
- Total new code: ~80 lines

### Files Not Changed
As required, no changes to: handler.py, main.py, gemini_client.py, ui/, tests/test_module2.py, or the given helper functions.



## Commit, 2026-12-12T16:52:26Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 2: answers from the handbook\"."
**Done:** Verified guide-docs files, staged all changes, ran key check (exit code 1 = no keys found), committed with message "Module 2: answers from the handbook"
**Decision:** Module 2 complete. Working directory clean. Commit hash: 68caaab

