# Code Generation Plan - Module 2: RAG over the handbook

# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: start = end of current heading, end = start of next heading (or end of text)
- [x] Extract and strip the text between boundaries
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question embedding vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] For each result, build a passage dict with:
  - rule_id, title, text, source from metadata
  - score calculated as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return the list of passage dicts (already sorted by Chroma)
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- [x] Build a set of valid rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- [x] Filter found IDs to keep only those in the valid set
- [x] Remove duplicates while preserving first occurrence order (use a set for tracking seen IDs)
- [x] Return the filtered list
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run all unit tests
- [x] Run all module 2 tests: `uv run pytest tests/test_module2.py -v`
- [x] Confirm all 6 non-live tests pass (live test skipped)

## Step 5: Build the index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"

## Step 6: Test real queries
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rule IDs mentioned in the reply appear in citations
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

## Step 7: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify all checks pass

## Step 8: Final verification
- [x] Review all three functions for correctness
- [x] Confirm no given code was modified
- [x] Confirm all requirements are met
