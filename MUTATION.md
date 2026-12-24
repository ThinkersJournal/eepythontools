# Mutation survivors

Tool: cosmic-ray 8.9.0 on all of `src/eepythontools`, 2026-12-24, limit 60 s per mutant, no timeouts and no mutant without a test run in either run. Two runs, then survivors only re-run after tests were added, so **the totals below are a partial rerun, not one run at one SHA**; a full run at the final SHA is pending.

| Part | Listed | Killed | Survived | Timeouts |
|---|---|---|---|---|
| every module except `collection_tools.py`: first pass | 663 | 568 | 95 | 0 |
| ... after `tests/test_survivors_round5.py`, survivors re-run only | 663 | 647 | 16 | 0 |
| `collection_tools.py`: first pass (current tests) | 282 | 264 | 18 | 0 |
| ... after the same file, survivors re-run only | 282 | 278 | 4 | 0 |
| **whole package, combined** | **945** | **925** | **20** | **0** |

The 20 survivors are all equivalent (reasoned, not proven):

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
