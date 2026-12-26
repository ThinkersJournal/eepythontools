# Mutation survivors

Tool: cosmic-ray 8.9.0, one full run on all of `src/eepythontools` at commit 7531b84 (2026-12-24), limit 60 s per mutant against a baseline suite time of 9.5 s (80 tests, measured at 5650be3, no mutation applied): 945 listed, 925 killed, 20 survived, 0 timeouts, 0 without a test run.

Earlier partial runs (every module but `collection_tools.py`, then `collection_tools.py` alone, then survivors only re-run after new tests) gave the same 925 and 20; the full run is the number to quote. The survivors are the same 20 as in those runs, listed by file and line.

All 20 survivors are equivalent (reasoned, not proven):

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 4 | `finance_tools.py` 29 and 31, `% 10` to `+ 10` and to `- 10` | The digit sum is used only mod 10, which adding or subtracting 10 leaves unchanged |
| equivalent | 1 | `finance_tools.py` 27, `== 1` to `>= 1` | `position % 2` is only 0 or 1 |
| equivalent | 1 | `finance_tools.py` 31, `==` to `is` | Both sides are small ints, which Python caches |
| equivalent | 4 | `graph_tools.py` 51, 67, 71, 112, `is` to `==` | `GraphNode.__eq__` compares graph identity and the node id, and ids are unique within a graph; `Graph` has no `__eq__`, so `==` on graphs is identity |
| equivalent | 1 | `graph_tools.py` 67, `==` to `is` | Node ids are small ints |
| equivalent | 1 | `process_tools.py` 47, `function[0]` to `function[-1]` | `function` is a one-element list |
| equivalent | 1 | `date_time_tools.py` 56, `<` to `<=` | Differs only at an exact clock tick |
| equivalent | 1 | `generic_pubsub.py` 54, `>` to `>=` | Same: exact clock tick |
| equivalent | 2 | `generic_pubsub.py` 60, `<=` to `==` and to `is` | The deque is bounded, so its length never exceeds `maxlen`; small ints |
| equivalent | 3 | `collection_tools.py` 46, 91, 202, `<=` to `<` on the timeout check | Differs only at an exact clock tick |
| equivalent | 1 | `collection_tools.py` 158, `> 0` to `!= 0` | The remaining count is `count - 1` after the item was found, so it is never below zero |
| logging-only | 0 | | |
| unreachable | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | |
