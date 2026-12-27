# Changelog

## Unreleased (the number is allocated at gate time)

- Docstrings now match the code for the collection, date/time, finance, function, graph, iterable, process, hypothesis and generic pub/sub tools (7 were wrong, 30 were missing). No behaviour change; 33 tests pin the claims.
- `MUTATION.md` records `hypothesis_tools.py` (148 mutants, all killed) and `unicode_tools.py` (35 listed, 31 killed, 4 hand-checked).

## 0.3.0 - 2026-12-27 (allocated by pm-assist; Breaking: pre-1.0 minor bump)

- **Breaking:** `network_tools.tcp_pubsub` is removed (its classes could not be constructed).
- `first_item_must_match` is documented as accepted and without effect.
- The `fastapi` dependency is dropped and mypy runs in strict mode.
- The README documents more of the behaviour (signatures, `TimeOut`, the graph classes, `Publisher`) and corrects the line on repeats: `[1, 2]` contains `[1, 1]`.

## 0.2.0 - 2026-12-26 (allocated by pm-assist; Breaking: pre-1.0 minor bump)

- **Breaking:** the minimum Python is now 3.13; 3.12 users stay on the previous release.
- `contains_all_from` applies its nesting and time limits inside lists and mappings.
- The time limit error message now has a space after the module name.
