# Requirements - Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions from the company handbook instead of Gemini's general knowledge. The Finance team must be able to verify every answer, so the desk finds relevant rules, gives them to Gemini as context, and shows only the rules that the search actually found—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** The handbook text is split into one passage per rule (12 rules total). Each passage has a rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the rule's content), and full_content (what gets embedded: "{rule_id} {title}\n\n{text}").

**How it works:** Use the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next heading, with whitespace trimmed. This keeps passages focused—FIN-001 doesn't swallow FIN-003.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the right title, includes "2,500" in its text, and doesn't contain "FIN-003".

---

### FR2: Search by meaning, not keywords
**What:** Given a question, return the TOP_K (5) most relevant passages from the handbook, best match first. Each passage includes rule_id, title, text, source, and a score from 0 to 1 showing how close the match is.

**How it works:** Turn the question into a vector using `embed_question()` (Gemini embeddings with task type RETRIEVAL_QUERY). Query the ChromaDB collection (opened with `open_collection()`) using cosine distance. Calculate each passage's score as `1 - distance`, clamped to [0, 1]. A perfect match scores near 1.0.

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder pointing at FIN-003 and checks it comes first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted by score (descending), all scores are in [0, 1], and each passage has the required fields.

---

### FR3: Filter out hallucinated rule IDs
**What:** When Gemini's reply mentions rule IDs, some may be real (found by search) and some made up. Return only the IDs that appear in the search results, in the order the reply first mentions them. This ensures the desk never shows FIN-099 or other fake rules as sources.

**How it works:** Scan the reply with the `RULE_ID` regex pattern (`[A-Z]+-\d{3}`), case-sensitive. For each ID found, check if it's in the passages list. Keep only the IDs that match, preserving reply order and removing duplicates.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives passages [FIN-001, FIN-003] and a reply mentioning "FIN-099 and FIN-001", expecting only ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full handler and verifies FIN-099 doesn't appear in citations even though the reply mentions it.

---

## Guardrails

### G1: No rule swallowing
**Risk:** If rule boundaries are wrong, one rule's text could include the next rule's heading and content, making passages too long and mixing unrelated topics.

**Prevention:** Each rule's text stops exactly at the next heading (detected by `RULE_ID_PATTERN`). The test verifies "FIN-003" doesn't appear in FIN-001's text.

**How we know it works:** `test_each_rule_has_its_id_title_and_text()` explicitly checks this boundary.

---

### G2: No fake sources
**Risk:** If Gemini mentions a rule ID the search never found (a hallucination), showing it as a source would mislead the Finance team. They might look for FIN-099, which doesn't exist, or trust an answer that isn't actually grounded in the handbook.

**Prevention:** `found_rule_ids()` acts as a filter: only IDs present in the passages list are returned. Plain Python logic (no AI call), so it can't be tricked.

**How we know it works:** `test_a_made_up_rule_is_never_shown_as_a_source()` uses a reply that mentions FIN-099 and verifies it doesn't appear in the citations list.

---

### G3: Score accuracy
**Risk:** If scores are wrong (raw distance instead of similarity, or not clamped), the desk might show low-confidence matches as high-confidence, or crash on edge cases.

**Prevention:** Score is always `max(0, min(1, 1 - distance))`, matching the module requirement. Chroma uses cosine distance in [0, 2], so `1 - distance` can be negative or > 1; clamping fixes this.

**How we know it works:** `test_the_closest_rule_comes_first()` checks the score is > 0.99 for a near-perfect match. `test_passages_are_best_first_with_all_their_fields()` verifies all scores are in [0, 1].

---

## How Requirements Will Be Tested

1. **Unit tests (locked):** `uv run pytest tests/test_module2.py` must pass with all 6 tests (the live test is skipped unless `RUN_LIVE=1`). These use a fake embedder and throwaway index, so no API key is needed.

2. **Index building:** `uv run build_index.py` must end with "Rules indexed: 12", confirming all rules were parsed.

3. **Real query (FIN-001):** `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001, and the citations list should only contain rule IDs the reply actually mentions (no hallucinations).

4. **Made-up rule (FIN-099):** `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099, even if Gemini tries to respond about it.

5. **Linting:** `uv run check.py` passes every line, ensuring code quality.
