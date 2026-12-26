"""Run the README's usage example, so what it says stays true."""

import re
from pathlib import Path


def test_the_readme_usage_block_runs() -> None:
    readme = (Path(__file__).parent.parent / "README.rst").read_text(encoding="utf-8")
    blocks = re.findall(r"^\.\. code:: python\n\n((?:(?:   .*)?\n)+)", readme, re.MULTILINE)
    assert len(blocks) == 1
    code = "\n".join(line[3:] for line in blocks[0].splitlines())
    exec(compile(code, "README.rst", "exec"), {"__name__": "readme"})
