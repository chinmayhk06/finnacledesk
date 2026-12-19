# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should a rule's text include:
- **A. Only the paragraph(s) under its heading, stopping at the next heading (Recommended)**
- B. Everything up to and including the next heading
- C. Everything including nested sub-lists that come after the next heading
- D. Other (please describe)

**Why A is recommended:** The tests show "FIN-003 must not appear in FIN-001's text", meaning each rule owns only its own section. This keeps passages focused and prevents one rule from swallowing the next.

[Answer]:A

---

## Question 2: Score calculation
The score returned by `search()` represents how similar the question and passage are. Should it be:
- **A. 1 minus the cosine distance, clamped to [0, 1] (Recommended)**
- B. The raw cosine distance from Chroma
- C. A normalized similarity that inverts distance differently
- D. Other (please describe)

**Why A is recommended:** The module prompt says "score is 1 minus the cosine distance", and tests expect scores near 1.0 for close matches. Clamping ensures the score stays in [0, 1] even with floating-point errors.

[Answer]:A

---

## Question 3: Filtering cited rule IDs
When a reply mentions rule IDs, some may be real (found by search) and some made up (like FIN-099). Which IDs should `found_rule_ids()` return?
- **A. Only IDs that appear in the passages list, in reply order (Recommended)**
- B. All IDs mentioned in the reply, without checking
- C. IDs in passages, sorted alphabetically
- D. Other (please describe)

**Why A is recommended:** The requirement says "a rule ID the search didn't find is never returned", and the test verifies FIN-099 (not in passages) is filtered out. Reply order matters because the desk shows sources in the order they're first cited.

[Answer]:A

---

## Question 4: Handling whitespace in rule text
Should the rule text have leading/trailing whitespace trimmed?
- **A. Yes, strip whitespace from both ends (Recommended)**
- B. No, preserve all whitespace exactly as in the handbook
- C. Only strip leading whitespace
- D. Other (please describe)

**Why A is recommended:** Clean text improves embedding quality and makes passages easier to read. Markdown parsing naturally adds extra newlines, and stripping them doesn't lose meaning.

[Answer]:A

---

## Question 5: Empty or malformed rules
If the handbook has a heading with no text (or text that's just whitespace), should `split_into_rules()`:
- **A. Include it as a rule with empty text (Recommended)**
- B. Skip it entirely
- C. Raise an error and stop
- D. Other (please describe)

**Why A is recommended:** The saved handbook is well-formed (12 rules with content), but robust parsing shouldn't crash on edge cases. Including empty rules lets the index builder decide what to do, and tests will reveal if it's a problem.

[Answer]:A

---

## Question 6: Case sensitivity for rule ID matching
When finding rule IDs in the reply, should matching be:
- **A. Case-sensitive (FIN-001 matches, fin-001 does not) (Recommended)**
- B. Case-insensitive (FIN-001 and fin-001 both match)
- C. Only uppercase IDs are valid
- D. Other (please describe)

**Why A is recommended:** The handbook uses uppercase IDs (FIN-001, AUTO-001), Gemini is instructed to cite them in that format, and the regex pattern `[A-Z]+-\d{3}` only matches uppercase. Case-sensitive matching is simpler and matches the domain.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable:** Rules always start with `### **[ID] [Title]**`, and the given `RULE_ID_PATTERN` correctly matches this format.

2. **Chroma returns results in best-first order:** The collection's `query()` method with `n_results=TOP_K` returns passages sorted by distance (closest first), so we don't need to re-sort.

3. **Embeddings are always available:** The `embed_question()` function will succeed (has a valid API key), and error handling is the caller's responsibility.

4. **Rule IDs are unique:** Each rule ID appears exactly once in the handbook, so there's no ambiguity when matching passages to cited IDs.

5. **The tests define correctness:** Since the tests are locked and use a fake embedder with known vectors, passing them proves the implementation is correct.
