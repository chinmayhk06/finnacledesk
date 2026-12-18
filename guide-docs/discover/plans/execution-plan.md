# Execution Plan - Module 2: RAG over the handbook

## Files to Change (in order)

### 1. `build_index.py` - Function: `split_into_rules()`
**What:** Parse the cleaned handbook text into a list of rule dictionaries.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of document)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why first:** The index builder needs this to work before it can embed and store passages.

---

### 2. `handbook_search.py` - Function: `search()`
**What:** Find the TOP_K handbook passages closest to a question.

**Implementation approach:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query collection with the vector, requesting TOP_K results
- For each result, extract metadata and calculate score as `max(0, min(1, 1 - distance))`
- Build passage dicts with rule_id, title, text, source (from metadata) and score
- Return list of passages (already sorted by Chroma, best first)

**Why second:** Depends on the index existing, but `found_rule_ids()` doesn't depend on this.

---

### 3. `handbook_search.py` - Function: `found_rule_ids()`
**What:** Filter reply's cited rule IDs to only those the search found.

**Implementation approach:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of rule IDs from passages list for fast lookup
- Iterate through found IDs in order, keeping only those in the passages set
- Remove duplicates while preserving first occurrence order
- Return list of valid rule IDs

**Why third:** Pure logic function, no external dependencies, can be tested immediately.

---

## Tests to Write

**None.** The locked test file `tests/test_module2.py` has complete coverage:
- `test_the_handbook_splits_into_its_12_rules()` - validates rule count and IDs
- `test_each_rule_has_its_id_title_and_text()` - validates rule boundaries and content
- `test_the_closest_rule_comes_first()` - validates search ordering and scoring
- `test_passages_are_best_first_with_all_their_fields()` - validates passage structure
- `test_only_rule_ids_the_search_found_are_kept()` - validates ID filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates end-to-end filtering
- `test_live_the_meal_question_finds_fin_001()` - validates real search (skipped unless RUN_LIVE=1)

Additional testing through CLI commands covers real usage scenarios.

---

## What We Will NOT Do

1. **Not changing given code:** The download, cleaning, embedding, and ChromaDB storage in `build_index.py` stay as-is. The helpers `open_collection()` and `embed_question()` in `handbook_search.py` are unchanged. The handler, server, UI, and locked tests remain untouched.

2. **Not adding error handling beyond requirements:** The given code handles missing API keys and index files. Our functions assume valid inputs (clean text for splitting, working embedder for search, non-null parameters). Error cases are the caller's responsibility.

3. **Not optimizing embeddings:** We use Gemini's embedding model as given, one `types.Content` per text, with task types RETRIEVAL_DOCUMENT (passages) and RETRIEVAL_QUERY (questions). No batching, caching, or model changes.

4. **Not changing ChromaDB settings:** The collection uses cosine distance and stores embeddings exactly as `build_index.py` creates them. We don't tune HNSW parameters, change the distance metric, or add filters.

5. **Not adding features:** No relevance threshold filtering, no passage re-ranking, no multi-query expansion, no metadata filtering. Just the three functions the module requires.

---

## Summary

**Two files change:** `build_index.py` (one function) and `handbook_search.py` (two functions). No new tests needed; the locked tests define correctness. The plan is minimal: build exactly what the requirements describe, nothing more.
