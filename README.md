# Quoth

**Quote-reply in your terminal.** Select one line of an AI answer, comment on
it, and reply to *that* — not to the whole wall of output. Stack several quotes
and send them as a single message.

For [Claude Code](https://claude.com/claude-code). ~300 lines of Python, no
dependencies.

```
select a line · copy

$ !q "is that true for tmux too?"
  ┌ quote 1
  │ A terminal sees an undifferentiated byte stream.
  ↳ is that true for tmux too?
  └ 1 pending · !ql list · !qd undo · /q send

$ !q "this is the part I want"
  ┌ quote 2
  │ OSC 133 gives semantic command blocks
  ↳ this is the part I want
  └ 2 pending · !ql list · !qd undo · /q send

$ /q
⏺ Answering both, in order…
```

## Install

```sh
git clone https://github.com/jaal/quoth && python3 quoth/install.py
```

It installs five small commands into `~/.local/bin` and writes the `/q` slash
command into `~/.claude/commands`. It prints exactly what it touched, never
edits your shell config, and `python3 install.py --uninstall` reverses all of
it. Use `--dry-run` to see the plan first.

Restart Claude Code afterwards so it picks up the new PATH and slash commands.

## Use

| | |
|---|---|
| `!q "comment"` | stash: clipboard + comment onto the pile (`!qa` is a synonym) |
| `/q` | send: flush every pending quote as one message |
| `/q your reply` | send, with an overall remark on top |
| `!qn` | number the clipboard, ready to slice |
| `!qm 3 "a" 7 "b"` | several quotes out of **one** copy, by line number |
| `!ql` | list what's pending |
| `!qd` / `!qc` | drop the last entry / clear the pile |

The prefix carries the meaning: **`!q` stashes, `/q` sends.**

### Several quotes from one copy

Each `!q` reads the clipboard once, so four quotes would normally mean four
copies. To get several quotes out of a **single** copy, number it and slice it:

```
select the whole passage · copy

!qn                                      # print it with line numbers
!qm 1 ok 3 ok 5 ok 7 "still in dark mode"  # four quotes, four comments, one line
/q
```

A selector is a line number (`7`) or a range (`3-5`). Each comment is one shell
word — quote it if it contains spaces.

Stashing is free. `!` is Claude Code's bash mode, which runs a command without
asking the model anything, so you only spend a turn when you send with `/q`.
That is the entire reason the buffer exists.

**Screenshots work too.** If the clipboard holds an image rather than text, it
is saved next to the buffer and the flushed prompt tells the agent to read it.

### Three rules, each enforced by the tool

1. **Quote the comment.** Claude Code's `!` runs through your shell; zsh errors
   on unmatched globs, so a bare `!q what is this?` dies on the `?`.
2. **One `!q` per line.** `!` is the prefix into the shell, not part of the
   command, so it cannot appear twice. `!q "a" !q "b"` is rejected rather than
   silently becoming one quote commented `a !q b`.
3. **One quote per copy.** Quote 2 needs a fresh copy; re-adding an unchanged
   clipboard is rejected as a duplicate.

## Why a terminal needs this

A terminal sees an undifferentiated stream of bytes. It can select a rectangle
of text, but it has no idea the region was "the third paragraph of the answer",
so there is nothing to attach a reply to. OSC 133 shell integration gives
semantic *command* blocks, but a whole agent session is one command block —
exactly one level too coarse.

Quoth sidesteps the problem entirely by going through the clipboard instead of
trying to parse the screen.

## Platform support

| | Text | Images |
|---|---|---|
| macOS | ✅ `pbpaste` | ✅ AppleScript |
| Linux / Wayland | ⚠️ `wl-paste` | ⚠️ `wl-paste` |
| Linux / X11 | ⚠️ `xclip` | ⚠️ `xclip` |
| Windows | ⚠️ PowerShell | ⚠️ PowerShell |

✅ tested · ⚠️ implemented but not yet verified by the author — reports welcome.

Run `tquote doctor` to see which backend was detected and whether it can read
your clipboard.

**Codex** reads custom prompts, so single-quote replies work there, but it has
no equivalent of `!` bash mode — so there is no free stacking, and the flow
loses its point.

## Privacy

Quoth reads your clipboard, writes to a file under your home directory, and
prints text into your own terminal. No server, no account, no telemetry.
Quoted screenshots are saved locally and pruned after seven days.

Note that pending quotes contain whatever you quoted. They live in
`~/.claude/tmp/quotes/<hash of cwd>/` and are never part of this repo.

## Known limits

- Two Claude Code sessions in the **same directory** share one buffer, since
  buffers are keyed on the working directory. Whichever runs `/q` first takes
  everything.
- `!qd` only pops the last entry; there's no "drop #2".
- Quotes are text, not anchors — the tool doesn't yet know *which message* a
  passage came from.

## License

MIT. See [LICENSE](LICENSE).
