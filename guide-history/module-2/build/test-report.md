# Test Report - Module 2: RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
===================================== test session starts ======================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\chinm\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                              collected 7 items                                                                               
tests\test_module2.py ......s                                                             [100%]
================================= 6 passed, 1 skipped in 1.16s =================================
```

**Status:** ✓ PASS - All 6 non-live tests passed, 1 live test skipped

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** Final output lines:
```
2026-12-18 16:11:31,576 - __main__ - INFO - ============================================================
2026-12-18 16:11:31,576 - __main__ - INFO - ✓ Index building complete!
2026-12-18 16:11:31,576 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 16:11:31,576 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 16:11:31,576 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 16:11:31,576 - __main__ - INFO - ============================================================
```

**Status:** ✓ PASS - Ends with "Rules indexed: 12"

---

## Real Query: Meal Limit (FIN-001)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply excerpt:**
```
Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001 (the whole bill limit per meal):

* **Grade 1:** ₹1,500 (FIN-001)
* **Grade 2:** ₹2,000 (FIN-001)
* **Grade 3:** ₹2,500 (FIN-001)
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only...",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Status:** ✓ PASS - FIN-001 cited, only rules mentioned in reply appear in citations

---

## Made-up Rule Query (FIN-099)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:**
```
The handbook passages provided do not contain any information about rule FIN-099. If you have questions regarding this, please ask the Finance team.
```

**Citations:** No "citations" field present (confidence shows "unsure" instead)

**Status:** ✓ PASS - FIN-099 does NOT appear in citations

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Individual checks:**
1. ✓ Environment Settings
2. ✓ Chat Page (GET /)
3. ✓ Employees Endpoint (GET /api/employees)
4. ✓ Chat Endpoint (POST /api/chat)
5. ✓ Gemini API
6. ✓ LangSmith Tracing
7. ✓ Handler Function
8. ✓ Handbook Index (Module 2)

**Status:** ✓ PASS - All checks passed

---

## Summary

All tests passed successfully:
- 6/6 unit tests (fake embedder, no API key needed)
- Index builds with 12 rules
- Real queries cite correct rules (FIN-001)
- Made-up rules are filtered out (FIN-099)
- All code quality checks pass

The three functions implement retrieval-augmented generation correctly: splitting the handbook into passages, searching by semantic similarity, and filtering citations to prevent hallucinated sources.
