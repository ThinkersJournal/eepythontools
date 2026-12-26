# README claims changed on the feature branch, and the tests that hold them

Checked 2026-12-26 against `features` (not rebased onto `floor-313` yet). This file covers the README lines the feature branch changed or added. Hand breaks: `.lane-state/pytools-breaks/hb-eepy1.py`, `hb-eepy2.py`, `hb-eepy3.py`.

| README claim | Test |
| --- | --- |
| `network_tools.tcp_pubsub` is gone, and the README no longer mentions it | `test_tcp_pubsub_is_gone` (import raises `ModuleNotFoundError`; the README text has no `tcp_pubsub`) |
| `first_item_must_match` is accepted | `test_the_parameter_is_still_accepted_and_the_readme_says_it_has_no_effect` (the signature) |
| `first_item_must_match` has no effect: the answer is the same with it on or off | `test_first_item_must_match_changes_nothing` (7 cases: reordered, repeated, mappings, `1`/`1.0`/`True`, NaN, nested lists) |
| The README says so in those words | `test_the_parameter_is_still_accepted_and_the_readme_says_it_has_no_effect` |

Untested: 0. The nesting sentence the floor branch rewrote is held by the floor tests; after the rebase it is the floor's wording.
