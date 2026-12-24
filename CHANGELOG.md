# Changelog

## 0.2.0 - 2026-12-26 (allocated by pm-assist; Breaking: pre-1.0 minor bump)

- **Breaking:** the minimum Python is now 3.13; 3.12 users stay on the previous release.
- `contains_all_from` applies its nesting and time limits inside lists and mappings.
- The time limit error message now has a space after the module name.
- **Breaking:** `network_tools.tcp_pubsub` is removed (its classes could not be constructed).
- `first_item_must_match` is documented as accepted and without effect.
- The `fastapi` dependency is dropped and mypy runs in strict mode.
