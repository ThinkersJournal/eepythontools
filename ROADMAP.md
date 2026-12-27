# Roadmap

1. Done (branch `features`): `network_tools.tcp_pubsub` is removed (its classes could not be constructed and no protocol was written). Breaking.
2. Done (branch `features`): `first_item_must_match` is kept, accepted, and documented as having no effect (list items are equality-only); pinned by tests including a NaN case.
3. Done: `tests/test_inheritable_and_function_tools.py` (10 tests; each fails when its behaviour is broken by hand: 6 breaks, 6 red) and `tests/test_hypothesis_tools.py` (already there); 107 tests pass.
4. Done: the `fastapi` dependency is dropped (no import of it in `src` or `tests`; `uv.lock` loses fastapi, starlette and opentelemetry-api; 97 tests pass).
5. Done: `strict = true` in `[tool.mypy]`; `mypy` reports no issues in 14 source files (it also passed under `--strict` before the setting was added).
6. A fresh reader given only the README uses the library with no guesses; fix what they guess.
7. Keep dependencies at their latest versions and the newest Python in CI.
8. Sweep open issues and PRs weekly until each has a disposition.
9. Mutation test the package and record the tool and baseline. Baseline 2026-12-24: cosmic-ray 8.9.0 on `src/eepythontools`, 377 of 926 killed, 539 survived, 10 without a test run (no mutation could be applied), 3 timeouts counted as killed (limit 60 s). Rounds 1 and 2 (d717116): 546 of 945 killed, 388 survived, 11 without a test run. Rounds 3 and 4, `collection_tools.py` (rerun alone): 220 of 282 killed, was 133, so 633 of 945 with the other modules unchanged. Equivalent among the rest of the lines examined (reasoned): timeout `<=` to `<` differs only at an exact clock tick, and `> 0` to `!= 0` because the count never goes below zero. Full run 2026-12-24 at 7531b84: 945 mutants, 925 killed, 20 survived, 0 timeouts; the 20 are all equivalent (reasoned, not proven), classes in `MUTATION.md`.
10. Publish to PyPI.
