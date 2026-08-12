#!/usr/bin/env python3
"""Install Quoth: the tquote script, its short wrappers, and the /q slash command.

    python3 install.py              install (or upgrade in place)
    python3 install.py --uninstall  remove everything it installed
    python3 install.py --dry-run    print what would happen, touch nothing

Everything it writes lives under your home directory. It never edits your shell
config; if the target directory is not on PATH it prints the line to add.
"""

from __future__ import annotations

import os
import shutil
import stat
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
MARKER = "<!-- installed by quoth — safe to delete -->"

# subcommand each short wrapper maps to
WRAPPERS = {"q": "add", "qa": "add", "ql": "list", "qc": "clear", "qd": "drop",
            "qn": "lines", "qs": "slice", "qm": "multi", "qw": "watch"}

# slash command -> (template file, description)
COMMANDS = {
    "q": ("q.md", "Quote-reply to selected terminal text or a pasted screenshot (alias of /quote)"),
    "quote": ("q.md", "Reply to text quoted from the terminal, Discourse-style (alias /q)"),
    "qm": ("qm.md", "Comment every captured quote in one line and send them all at once"),
}

UNIX_WRAPPER = '#!/bin/sh\nexec "{target}" {sub} "$@"\n'
WIN_WRAPPER = '@echo off\r\n"{python}" "{target}" {sub} %*\r\n'


def is_windows() -> bool:
    return sys.platform.startswith("win")


def bin_dir() -> Path:
    if is_windows():
        base = os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))
        return Path(base) / "Programs" / "quoth"
    return Path.home() / ".local" / "bin"


def commands_dir() -> Path:
    return Path.home() / ".claude" / "commands"


def on_path(directory: Path) -> bool:
    entries = os.environ.get("PATH", "").split(os.pathsep)
    return any(entry and Path(entry).expanduser() == directory for entry in entries)


def make_executable(path: Path) -> None:
    if not is_windows():
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def clipboard_status() -> tuple[bool, str]:
    """Reuse tquote's own detection so the installer and the tool never disagree."""
    try:
        import importlib.machinery
        import importlib.util

        # tquote has no .py extension, so spec_from_file_location alone yields a
        # spec with loader=None. Name the source loader explicitly.
        loader = importlib.machinery.SourceFileLoader("tquote", str(REPO / "bin" / "tquote"))
        spec = importlib.util.spec_from_loader("tquote", loader)
        module = importlib.util.module_from_spec(spec)
        loader.exec_module(module)
        backend = module.CLIP
    except Exception as exc:  # noqa: BLE001 — a broken import must not block install
        return False, f"could not probe the clipboard ({exc})"
    if backend.name == "none":
        return False, "no clipboard tool found — install xclip or wl-clipboard"
    return True, backend.name


def install(dry_run: bool = False) -> int:
    target_dir = bin_dir()
    cmd_dir = commands_dir()
    written: list[str] = []

    def do(action: str, path: Path, write) -> None:
        # Replace whatever is there, symlink included. Writing to a symlink
        # follows it and silently edits the target instead — which is how an
        # earlier install ended up modifying files outside the install dir.
        note = " (replacing a symlink)" if path.is_symlink() else ""
        written.append(f"{action} {path}{note}")
        if not dry_run:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.is_symlink() or path.exists():
                path.unlink()
            write()

    source = REPO / "bin" / "tquote"
    if not source.exists():
        print(f"error: {source} is missing — run this from a checkout of the repo.")
        return 1

    target = target_dir / "tquote"
    do("install", target, lambda: (shutil.copy2(source, target), make_executable(target)))

    for name, sub in WRAPPERS.items():
        path = target_dir / (f"{name}.cmd" if is_windows() else name)
        body = (WIN_WRAPPER.format(python=sys.executable, target=target, sub=sub)
                if is_windows() else UNIX_WRAPPER.format(target=target, sub=sub))
        do("install", path, lambda p=path, b=body: (p.write_text(b), make_executable(p)))

    for name, (source_name, description) in COMMANDS.items():
        template = (REPO / "commands" / source_name).read_text()
        path = cmd_dir / f"{name}.md"
        body = (template
                .replace("__TQUOTE__", str(target))
                .replace("__DESCRIPTION__", description)
                + "\n" + MARKER + "\n")
        do("install", path, lambda p=path, b=body: p.write_text(b))

    print(f"quoth → {target_dir}\n")
    for line in written:
        print(f"  {line}")

    ok, detail = clipboard_status()
    print(f"\n  clipboard: {'✓' if ok else '✗'} {detail}")

    if not on_path(target_dir):
        print(f"\n  ! {target_dir} is not on your PATH. Add it:")
        if is_windows():
            print(f'      setx PATH "%PATH%;{target_dir}"')
        else:
            print(f'      echo \'export PATH="{target_dir}:$PATH"\' >> ~/.zshenv')
        print("    Then restart your terminal (and Claude Code) so it picks the change up.")

    if dry_run:
        print("\n(dry run — nothing was written)")
        return 0

    print("\nDone. In any Claude Code session:")
    print('  select text · copy · !q "your comment"   → stash a quote')
    print("  !ql / !qd / !qc                          → list / undo / clear")
    print("  /q                                       → send them all")
    return 0


def uninstall(dry_run: bool = False) -> int:
    removed: list[str] = []
    target_dir = bin_dir()

    names = ["tquote"] + [f"{n}.cmd" if is_windows() else n for n in WRAPPERS]
    for name in names:
        path = target_dir / name
        if path.exists() or path.is_symlink():
            removed.append(str(path))
            if not dry_run:
                path.unlink()

    for name in COMMANDS:
        path = commands_dir() / f"{name}.md"
        # Only delete files this installer wrote — never a hand-written command.
        if path.exists() and MARKER in path.read_text():
            removed.append(str(path))
            if not dry_run:
                path.unlink()

    if is_windows() and target_dir.exists() and not any(target_dir.iterdir()) and not dry_run:
        target_dir.rmdir()

    if not removed:
        print("Nothing to remove — quoth does not appear to be installed.")
        return 0

    print("removed:")
    for path in removed:
        print(f"  {path}")
    print("\nYour pending quotes in ~/.claude/tmp/quotes were left alone; delete that")
    print("directory too if you want every trace gone.")
    if dry_run:
        print("\n(dry run — nothing was deleted)")
    return 0


def main() -> int:
    args = set(sys.argv[1:])
    unknown = args - {"--uninstall", "--dry-run", "-n"}
    if unknown:
        print(f"unknown option(s): {' '.join(sorted(unknown))}")
        print(__doc__)
        return 2
    dry_run = bool(args & {"--dry-run", "-n"})
    return uninstall(dry_run) if "--uninstall" in args else install(dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
