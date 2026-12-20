"""Check public text before and after the Pages generators run.

Read NUL-terminated commit messages from Git. Report positions only,
because a path, a file name or a generator error can contain private text.
"""

import html
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

# A root starts a path, not a component of another path or a variable expansion.
# Windows also accepts forward slashes. Source and JSON strings double backslashes.
DRIVE_HOME = r"[a-zA-Z]:[\\/]+(?i:users)[\\/]+"
ACCOUNT_WORD = r"""[^/\\\s"'<>\x60]+"""
HOME_PATH = re.compile(
    r"(?<![\w./\\}$~-])(?:file://)?"
    rf"(?:/?{DRIVE_HOME}|/(?P<root>Users|home)/)"
    rf"(?P<account>{ACCOUNT_WORD})"
)
# Spaces can occur in account names. A separator after more words puts them
# in the same component. A new drive path starts a separate match.
ACCOUNT_CONTINUATION = re.compile(
    rf"(?:[ \t]+(?!{DRIVE_HOME}){ACCOUNT_WORD})+[/\\]"
)

# Match whole account components. A standalone $HOME has no absolute root.
# Each exception specifies its root and file when the example depends on them.
PLACEHOLDERS = {
    "you": (None, None),  # Instructions and setup fixtures address the reader on any platform.
    "me": ("home", None),  # Workspace and command transcripts use the first person.
    # The environment test supplies a dummy HOME to check which variables survive.
    "x": ("home", Path("src/builder/agent/tests/test_units.py")),
    # The abbreviation example adds a suffix to show why a prefix match is insufficient.
    "namex": ("Users", Path("src/main.cpp")),
    # Emscripten's libfs.js creates this directory in the virtual file system.
    "web_user": ("home", Path("build/wiki-site/assets/caliper-replay/wasm/caliper-views.js")),
}

# Site links refer to repositories and Pages under the project organization.
SITE_OWNERS = {"sternbild-org"}
GITHUB_OWNER = re.compile(
    r"""(?i)//(?:www\.)?github\.com/+([^/?#\s"'<>]+)|//([^/\s"'<>]+)\.github\.io\b"""
)
EMAIL_SCHEME_RE = re.compile(r"mail" + r"to:", re.IGNORECASE)
EMAIL_ADDR_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def site_text_error(content: str) -> str | None:
    # The site publishes project links and no personal contact or copyright lines.
    text = html.unescape(content)
    for repo, pages in GITHUB_OWNER.findall(text):
        if (repo or pages) not in SITE_OWNERS:
            return "Unexpected GitHub owner."
    if EMAIL_SCHEME_RE.search(text) or EMAIL_ADDR_RE.search(text):
        return "Unexpected email link or address."
    if "\u00a9" in text:
        return "Unexpected copyright line."
    return None


def has_home_path(text: str, path: Path | None = None) -> bool:
    for match in HOME_PATH.finditer(text):
        placeholder = PLACEHOLDERS.get(match["account"])
        if placeholder is None or ACCOUNT_CONTINUATION.match(text, match.end()):
            return True
        root, example = placeholder
        if root is not None and root != match["root"]:
            return True
        if example is not None and example != path:
            return True
    return False


def check_text(data: bytes, source: str, path: Path | None = None) -> None:
    # Git treats a NUL as a binary marker. Decode marked Unicode text first.
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = data.decode("utf-16")
    elif b"\0" in data:
        return
    else:
        text = data.decode("utf-8", errors="replace")
    # One-based positions let the author find the line without disclosure in CI.
    for number, line in enumerate(text.splitlines(), 1):
        if has_home_path(line, path):
            sys.exit(f"::error::A home path occurs in {source}, line {number}.")


def check_inputs(messages: bytes) -> None:
    if not messages or not messages.endswith(b"\0"):
        raise ValueError
    for number, message in enumerate(messages.removesuffix(b"\0").split(b"\0"), 1):
        check_text(message, f"commit message {number}")

    # The index excludes local caches. Only regular files have public file contents.
    records = subprocess.check_output(["git", "ls-files", "--stage", "-z"], stderr=subprocess.DEVNULL)
    if not records.endswith(b"\0"):
        raise ValueError
    for number, record in enumerate(records.removesuffix(b"\0").split(b"\0"), 1):
        metadata, name = record.split(b"\t", 1)
        mode, _, stage = metadata.split()
        if stage != b"0":
            raise ValueError
        if mode in (b"120000", b"160000"):  # Git symlink and submodule.
            continue
        path = Path(os.fsdecode(name))
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError
        check_text(path.read_bytes(), f"tracked file {number}", path)


def check_output(root: Path, pages: tuple[str, ...], source: str) -> None:
    # A missing generator or a link to an existing page must not satisfy the build.
    if root.parent.is_symlink() or not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError
    required = {root / page / "index.html" for page in pages}
    number = 0
    for folder, dirs, files in root.walk(on_error=raise_error):
        if root == Path("site") and folder == root:
            # Deploy Pages excludes generator inputs and Python bytecode from the site.
            dirs[:] = [d for d in dirs if d not in ("templates", "__pycache__")]
            files = [f for f in files if f not in ("build_lists.py", "build_examples.py")]
        # Directory order varies by file system. Sort both lists for reproducible positions.
        dirs.sort()
        for name in sorted(files):
            path = folder / name
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                continue
            if not stat.S_ISREG(mode):
                raise ValueError
            data = path.read_bytes()
            if data and b"\0" not in data:
                required.discard(path)
            number += 1
            check_text(data, f"{source}, file {number}", path)
    if required:
        raise ValueError


def raise_error(error: OSError) -> None:
    raise error


def build(*args: str) -> None:
    # Generator output can quote the input. Only the exit status crosses this boundary.
    subprocess.run(
        [sys.executable, "-I", "-B", *args], check=True,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def main() -> None:
    check_inputs(sys.stdin.buffer.read())
    build("-m", "mkdocs", "build", "--strict")
    build("site/build_lists.py", "--check-index")
    build("site/build_examples.py")
    # Each generator must supply its published entry pages, even when other files exist.
    check_output(Path("site"), ("", "interfaces", "offerings", "contact", "examples"), "the built site")
    check_output(Path("build/wiki-site"), ("",), "the built docs")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError):
        sys.exit("::error::Cannot build or read all public outputs.")
