"""Regression test: the agent docs state the run.fork refusal in every mode.

A fork is refused in every mode, Allow all included, and no permission change
obtains one. The docs must say so, and must not group run.fork with the
commands that Allow all runs without a card.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = [
    ROOT / "docs" / "agents" / "side-chat.md",
    ROOT / "docs" / "agents" / "mcp-server.md",
    ROOT / "docs" / "agents" / "http-api.md",
]
FORK = re.compile(r"run[._]fork")
ALLOW_ALL_LINE = re.compile(r"^(\| Allow all |- Allow all)")
GRANTS_FORK = re.compile(r"\b(enable|enables|obtain|obtains|grants?)\b")


def _lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def _sentences(line):
    return [part for part in re.split(r"(?<=\.)\s+", line) if part]


def test_run_fork_refusal_holds_in_every_mode():
    for path in DOCS:
        lines = _lines(path)

        allow_all_lines = [line for line in lines if ALLOW_ALL_LINE.match(line)]
        assert allow_all_lines, f"{path.name}: no Allow all row or bullet found"
        for line in allow_all_lines:
            assert FORK.search(line), (
                f"{path.name}: the Allow all entry does not state the run.fork "
                f"refusal: {line!r}"
            )
            assert "refuses" in line and "every mode" in line, (
                f"{path.name}: the Allow all entry must say run.fork refuses in "
                f"every mode: {line!r}"
            )

        for line in lines:
            for sentence in _sentences(line):
                if not FORK.search(sentence):
                    continue
                assert "without a card" not in sentence or "refus" in sentence, (
                    f"{path.name}: a sentence groups run.fork with commands that run "
                    f"without a card: {sentence!r}"
                )
                assert not GRANTS_FORK.search(sentence) or "refus" in sentence, (
                    f"{path.name}: a sentence suggests a permission change obtains a "
                    f"fork: {sentence!r}"
                )
