# Quoth

**Quote-reply in your terminal.** Select one line of an AI answer, comment on
it, and reply to *that* — not to the whole wall of output. Stack several quotes
and send them as a single message.

For [Claude Code](https://claude.com/claude-code). ~300 lines of Python, no
dependencies.

```
$ !q is that true for tmux too
  ┌ quote 1
  │ A terminal sees an undifferentiated byte stream.
  ↳ is that true for tmux too
  └ 1 pending · !ql list · !qd undo · /q send

$ !q this is the part I want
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

It installs a handful of small commands into `~/.local/bin` and writes the `/q` slash
command into `~/.claude/commands`. It prints exactly what it touched, never
edits your shell config, and `python3 install.py --uninstall` reverses all of
it. Use `--dry-run` to see the plan first.

Restart Claude Code afterwards so it picks up the new PATH and slash commands.

## Use

```
select A → Cmd+C → !q first comment
select B → Cmd+C → !q second comment
select C → Cmd+C → !q third comment
/q
```

That's the whole tool. `!q` stashes a quote with your comment, `/q` sends them
all as one message. Stashing is free — `!` is Claude Code's bash mode, which
runs a command without asking the model anything, so you only spend a turn on
`/q`.

Three more for when you fumble:

| | |
|---|---|
| `!ql` | list what's pending |
| `!qd` | undo the last one |
| `!qc` | start over |

**One rule.** Comments don't need quotes — `!q this is about the buffer, not the
watcher` is fine. But `?`, `*` and `[` are eaten by zsh before quoth runs, so
`!q does this break?` fails. Quote it, or drop the question mark.

**Screenshots work too.** If the clipboard holds an image rather than text, it
is saved next to the buffer and the flushed prompt tells the agent to read it.

## If you need more

Everything below is optional. The four lines above are the tool.

<details>
<summary><b>Four or more quotes: let a watcher capture the copies</b></summary>

Above three quotes, arming a clipboard watcher costs fewer submissions than one
`!q` per line:

```
!qw on                                         # arm once
select A · copy   B · copy   C · copy   D · copy    # no typing at all
/qm ok // ok // ok // it's still in dark mode  # comments AND send, one line
!qw off
```

Comments are separated by `//` and never touch the shell, so `?` and
apostrophes are safe here. The watcher polls every 0.4s, records text only,
exits after fifteen idle minutes, and **captures everything you copy while
armed** — so arm it deliberately. `!qw status` says whether it's live.

The crossover is three quotes: below that, `!q` per line is fewer keystrokes
and less to remember, because you write each comment while looking at the
passage instead of pairing them from memory afterwards.

</details>

<details>
<summary><b>Several quotes out of one copy</b></summary>

When the passages all sit inside one block you already copied:

```
!qn                                        # print the clipboard, numbered
!qs 1 ok 3 ok 5 ok 7 "still in dark mode"  # four quotes from that one copy
```

Selectors are line numbers (`7`) or ranges (`3-5`).

</details>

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
