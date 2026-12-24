# Mutation survivors

Tool: cosmic-ray 8.9.0, rerun 2026-12-24 on every module of `src/eepythontools` except `collection_tools.py` (663 mutants; limit 60 s). First pass: 568 killed, 95 survived. `tests/test_survivors_round5.py` then killed 79 of the 95 (survivors re-run only; the other 568 were not re-run after the new tests were added). Result: 647 of 663 killed, 16 survived, all equivalent (reasoned, not proven).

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
| logging-only | 0 | | |
| unreachable | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | |

`collection_tools.py` is not covered here: rerun alone it killed 220 of 282; its 62 survivors are not yet classified.
