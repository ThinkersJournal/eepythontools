# Roadmap

1. Write `network_tools.tcp_pubsub`, or remove it.
2. Define what `first_item_must_match` in `contains_all_from` should do; today list items
   must be equal, so it has no effect.
3. Test `function_tools`, `hypothesis_tools` and `inheritable_object` directly.
4. Drop the `fastapi` dependency if nothing comes to use it.
5. Restore strict mypy.
6. A fresh reader given only the README uses the library with no guesses; fix what they guess.
7. Keep dependencies at their latest versions and the newest Python in CI.
8. Sweep open issues and PRs weekly until each has a disposition.
9. Mutation test the package and record the tool and baseline. Baseline 2026-12-24: cosmic-ray 8.9.0 on `src/eepythontools`, 377 of 926 killed, 539 survived, 10 without a test run (no mutation could be applied), 3 timeouts counted as killed (limit 60 s). Rounds 1 and 2 (d717116): 546 of 945 killed, 388 survived, 11 without a test run. Rounds 3 and 4, `collection_tools.py` (rerun alone): 220 of 282 killed, was 133, so 633 of 945 with the other modules unchanged. Equivalent among the rest of the lines examined (reasoned): timeout `<=` to `<` differs only at an exact clock tick, and `> 0` to `!= 0` because the count never goes below zero. Rerun 2026-12-24 on every other module (663 mutants): 647 killed after `tests/test_survivors_round5.py`, 16 survived, all equivalent (reasoned); classes in `MUTATION.md`. `collection_tools.py` rerun 2026-12-24: 278 of 282 killed, 4 equivalent survivors; whole package 925 of 945 (a partial rerun, see `MUTATION.md`).
10. Publish to PyPI.
