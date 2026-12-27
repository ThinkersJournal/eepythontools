# Cold-reader trial (README only), 2026-12-24

Reader: fresh Sonnet subagent, README pasted, no tools. (A Haiku reading of the same text was also taken; it is **not** a cold trial, and its guesses were a subset.) 25 guesses, 7 tensions.

Fixed in README, each pinned by a test in `tests/test_readme_cold_reader.py` (checked against the code first; guess numbers are the reader's):
- 7/12: list order ignored, repeats counted; TimeOut end beats duration; 14: `time_remaining()` negative after expiry; 13/16: naive strings fail at `isexpired()`, `Z` is UTC; future start unchanged.
- 17: CUSIP takes lower case, TypeError for non-str. 22: remove_from_iterable removes all, returns list, None when empty. 23: caseless = casefold + NFD (not accent stripping); relations list. 3/4: call_based_on_type takes any mapping, forwards args. 19/20: self-loop allowed; removing a stranger raises `GraphNeighborDoesNotExistError`. 25: publish with no subscribers is a no-op, unknown remove raises KeyError, duplicate name replaces the buffer. 24: RunRepeatedly passes args.

Left, with reasons: 2 and 1 (import path) are answered by the usage block; 10 (nesting depth boundary) and 11 (timeout monkeypatch) are in the README and `tests/test_survivors_round5.py`; 21 (hypothesis NaN) and 18 (Graph listing nodes: no traversal API exists) are limits, not claims; "SyntaxError for bad arguments" is already stated; `tcp_pubsub` import is stated as non-working.
Not run: a README trial on the text edited after this one (untrialled).

## Narrow check on the edited text (Haiku, edited sentences only; not a README trial)
Found and fixed: eepy: list-of-mapping containment wording (now: mappings by containment, list items by equality; test), "give an end or a duration" vs "end wins" (comment amended), remove_from_iterable bullet (rewritten), naive datetimes (now stated; test). Left: "interval" unit (seconds, stated in the usage block). p2s: Poetry `optional = true` vs project tables (now scoped to files without `[project.optional-dependencies]`), "present" (now: the key is there, even empty; test), repeats (exact text, first keeps place; test), "markers" (now environment markers).
The sentences edited after this check are untrialled.

## Round 2 (fresh Sonnet, README only, 2026-12-24)
Reader guesses were checked against the code; the answerable ones are now README sentences, each with a test that fails when the behaviour is changed by hand. Left: guesses the README already answers, and behaviour not worth a sentence (thread-safety of `Publisher`, builders other than text/HTML). A round 3 is needed to confirm no answerable guess remains; the text edited after round 2 is untrialled.

## Round 3 (fresh Sonnet, README-only file, 2026-12-24; the reader opened a README-only copy with Read, not pasted text)
Again ~22-25 guesses each (the reader fills its cap). Fixed: contradictions the reader named (pypilib `summary()` wording; eepythontools exception bullet and TimeOut `TypeError` points; p2s "stops at that file" and `dynamic`); eeclouds passed-file name, order, empty file, safe YAML, Windows without `LOCALAPPDATA`; rush redirects. Left: guesses the README already answers, vendor-side questions (rush), and unimplemented commands (eeclouds). Not converged to "none": the cap of 25 means a reader never reports none while any marginal guess exists. The text edited after round 3 is untrialled.

## Stop rule and round counts (agreed with pm-ants 2026-12-24)
Stop when a round yields 0 new hard contradictions and every remaining guess is README-answered, vendor-side or unimplemented. Guesses per round (cap 25 per reader, round 1 reader capped differently): round 1 = 25, round 2 = 25, round 3 = 25. Text edited after round 3 gets a narrow Haiku check (labelled narrow), not a round 4.

## Narrow check after round 3 (Haiku, edited sentences only; not a README round)
Found and fixed in the README: ambiguous wording only (rush "your key" and how `retries` counts tries; eeclouds a null-only file (now stated, test added, RED on a hand break) and "any other system"; eepythontools naive-input failure points and the nesting-depth wording; pypilib which methods are excluded; p2s "that file" and Poetry's table named). The sentences changed by these fixes are untrialled.

## Round 4 (fresh Sonnet, README-only copy, 2026-12-27, at the `features` README)
Guesses 25 (the reader's cap), each checked against the code by a second Sonnet pass (read-only) and my own reading of the fixes. Kinds: A = README already answers, B = README silent and the code has a definite answer, C = implementation detail or vendor-side, D = README contradicts itself or the code. **A=9 B=14 C=2 D=0.** README unchanged by this round (hard contradictions D=0). B left, all undocumented signatures or defaults: contains_all_from parameters and set-vs-list handling, TimeOut parameter names, call_based_on_type argument order, Graph extras, hypothesis strategies, Publisher signature and buffer wording, ISO subset.
Stop rule not met: B gaps remain, so this is "stopped at round 4, not converged" for the B gaps; no round 5 run. The two passes shared a method (both Sonnet), so agreement between them is not independent evidence.

### After round 4 (2026-12-27)
B gaps (14) by topic, each with a README sentence and a test red by hand except where noted: contains_all_from signature, types and `max_nesting_depth` (2, 3, 4); TimeOut names and `time_elapsed` (8, 11); `call_based_on_type` argument order and mapping order (12, 13); Graph attributes, permissions, identity and duplicates (14, 15); hypothesis strategies (16: the "never a tuple" and "no arguments" tests not hand-broken); `InheritableObject` (17); Publisher defaults, expiration and buffer wording (21, 24); ISO strings (25, date-only is naive). The Graph remove-permission path is documented, not tested. Round 5 not yet run.

### Round 5 (fresh Sonnet readers, README-only copy, then a second Sonnet code check; not independent), 2026-12-27
Round 5 (A/B/C/D 14/7/3/1). D: the README said list repeats are counted; the code only checks length and that each item equals some item (`[1, 2]` contains `[1, 1]`) - fixed with a test red by hand. B fixed: timeout constant, TimeOut start, Graph connections and `get_neighbors_with_attribute`, permission hook, add/remove order and `remove_all`, aware-datetime expiration. Round 6 not run.
Not converged: each round still finds new B gaps and, in two repos, a wrong README sentence (D); stopped at round 5 by this lane, not by the stop rule.

### Round 6 (fresh Sonnet readers, README-only copy, then a Sonnet code check; not independent), 2026-12-27
Round 6 (39 guesses; A/B/C/D 23/9/6/1). A = README already answers it or not a real doubt; B = README silent on behaviour a user needs; C = taste or not checkable; D = README sentence wrong against the code. D: `is_valid_cusip` was said to raise TypeError for anything but a string (a wrong-length or bad-character string returns False); the duration is ignored, not checked, when an end is given. B fixed: generators used up, empty/non-iterable operands, non-daemon subscriber thread, naive expiration read against local `now()`, `RunRepeatedly` interval/start/stop, `unwanted` any iterable, caseless functions return bool. Each B/D has a test, red by hand. Round 7 not yet run.

### Round 7 (fresh Sonnet readers on the round-6 README, then a Sonnet code check; not independent), 2026-12-27
Round 7 (25 guesses; A/B/C/D 12/12/0/0). Its B items were triaged afterwards: NEED (an error at the API boundary, a default, a unit, a return shape, a side effect) got a README sentence and a test red by hand; TRIVIA (a docstring or the README already answers it) were reclassified C with the reason. The two passes shared a method (both Sonnet).

### Round 8 (fresh Sonnet readers on the post-round-7 README, then a Sonnet code check; not independent), 2026-12-27
Round 8 (25 guesses by table row; A/B/C/D 9/10/6/0). Stopped at round 8, not converged; last edits not re-read. Round-8 B items are not fixed.
