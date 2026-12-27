# Mutation survivors

Tool: cosmic-ray 8.9.0, one full run on all of `src/eepythontools` at commit c570008 (the `features` branch, 2026-12-25), Python 3.14.7, limit 60 s per mutant, baseline `pytest` passed first (116 tests): 945 listed, 740 killed, 205 survived, 0 timeouts, 0 without a test run. Survivors read from the results database by file and line.

**185 of the 205 are the union operator in type annotations** (`X | None` in `collection_tools.py` 24, 67, 121; `date_time_tools.py` 15-17; `function_tools.py` 14; `iterable_tools.py` 8; `generic_pubsub.py` 22, 23, 47), replaced by another operator. Under Python 3.14 annotations are not evaluated, so the mutant never runs (each mutated line is an annotation; proven below by the 3.13 rerun). **Proof (2026-12-25):** the same tree (`17895a3`, `src` identical to `c570008`) under Python 3.13.15, where annotations are evaluated, baseline 116 passed: 945 listed, 925 killed, 20 survived, 0 timeouts. All 185 annotation mutants are killed there; 0 `BitOr` survivors remain, and the 20 survivors are the equivalents below. So the 185 are an interpreter effect, not missing tests.

The earlier full run on `floor-313` at 7531b84 (945 / 925 / 20 / 0, different interpreter and different tree) did not count these as survivors; the two runs are not like for like, and this one is the number for `features`.

The other 20 survivors are the same 20 as in the floor run, by file and line:

All 20 of those are equivalent (reasoned, not proven):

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

## Rebase note (2026-12-26)

The SHAs above are from before this branch was rebased onto main (\`aa45f22\`, the merged floor-313); they no longer exist on the branch. The counts at \`c570008\` (3.14.7: 945 listed, 740 killed, 205 survived; 3.13.15 at \`17895a3\`: 945 / 925 / 20 / 0) cover \`src/eepythontools\` as it is now: \`git diff af8fc4b 2a2e41c -- src\` is empty. Later commits: the floor's nesting test (\`tests/test_mutation_survivors.py\`, 17 lines), \`CLAIMS.md\` and docs; no \`src\`.

## Mutants listed per module (read 2026-12-27 from `cosmic-ray init` on `src/eepythontools` at the `features` tree, before this commit; session database, not the earlier runs' reports, which were not kept)

Total 945. A file with 0 has no mutation site (only imports, docstrings, `pass`, or calls), so it is listed and has nothing to mutate; it is not skipped.

| file | mutants listed |
| --- | --- |
| `src/eepythontools/__init__.py` | 0 |
| `src/eepythontools/collection_tools.py` | 282 |
| `src/eepythontools/date_time_tools.py` | 136 |
| `src/eepythontools/finance_tools.py` | 149 |
| `src/eepythontools/function_tools.py` | 15 |
| `src/eepythontools/graph_tools.py` | 73 |
| `src/eepythontools/hypothesis_tools.py` | 148 |
| `src/eepythontools/inheritable_object.py` | 0 |
| `src/eepythontools/iterable_tools.py` | 12 |
| `src/eepythontools/network_tools/__init__.py` | 0 |
| `src/eepythontools/network_tools/generic_pubsub.py` | 81 |
| `src/eepythontools/process_tools.py` | 14 |
| `src/eepythontools/unicode_tools.py` | 35 |

### The files with 0 mutants, with a control in the same command (2026-12-27 06:57Z)

`cosmic-ray init` on `src/eepythontools` (timeout 60, `pytest -x -q`), then the count of `mutation_specs` rows per module path; the control module lists more than 0 in the same query. The earlier runs' own result databases were not kept, so this reads the listing, not those runs' reports.

```
(src/eepythontools/__init__.py, 0)
(src/eepythontools/network_tools/__init__.py, 0)
(src/eepythontools/inheritable_object.py, 0)
control: (src/eepythontools/hypothesis_tools.py, 148)
```

## `hypothesis_tools.py` and `unicode_tools.py` alone (2026-12-27)

cosmic-ray 8.9.0, Python 3.13.15, one run per module on `main` at `aa45f22` (before the features merge), 60 s limit, tests `tests/test_hypothesis_tools.py`, `tests/test_other_tools.py`, `tests/test_survivors_round5.py` and `tests/test_readme_cold_reader.py` (`pytest -x -q`).

| module | listed | killed | survived | incompetent |
| --- | --- | --- | --- | --- |
| `hypothesis_tools.py` | 148 | 148 | 0 | 0 |
| `unicode_tools.py` | 35 | 31 | 0 | 4 |

The 4 incompetent are the `==` on line 29 of `compare_caseless` replaced by `!=`, `is`, `>` and `<`: the tests failed, but cosmic-ray could not decode the failure output as UTF-8 (the Windows console wrote `ss` as byte 0xdf), so it recorded INCOMPETENT, not KILLED. I applied each of the four by hand and ran the same tests: each failed (`1 failed, 7 passed` with `-x`). The four hand-applied mutants, each run with the four test files above, each red:

| mutant (`compare_caseless`, line 29, column 35) | result |
| --- | --- |
| `==` to `!=` (`core/ReplaceComparisonOperator_Eq_NotEq`) | `1 failed, 7 passed` |
| `==` to `is` (`core/ReplaceComparisonOperator_Eq_Is`) | `1 failed, 7 passed` |
| `==` to `>` (`core/ReplaceComparisonOperator_Eq_Gt`) | `1 failed, 7 passed` |
| `==` to `<` (`core/ReplaceComparisonOperator_Eq_Lt`) | `1 failed, 7 passed` |

Rerun without `-x` on a clean `main` tree (`git diff` empty after restoring): for each of the four, the same three tests fail (`3 failed, 57 passed`): `tests/test_other_tools.py::test_compare_caseless`, `tests/test_survivors_round5.py::test_caseless_comparisons_agree_with_ordinary_ones` and `tests/test_readme_cold_reader.py::test_caseless_normalises_but_does_not_strip_accents`. So no survivor in either module; the earlier full run's survivor list named neither module either.
