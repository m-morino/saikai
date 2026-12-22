# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed (whole-system audit, 2026-12)
- **A folder with `_`, a space or non-ASCII letters in its name showed another
  project's sessions** in `--here` (and `--fav-current` could star an unrelated
  session): the folder → project-dir mapping now follows Claude Code's rule.
- **Session memory is separated per `CLAUDE_CONFIG_DIR`.** Another account's
  sessions no longer appear as "deleted", and an unreadable projects folder no
  longer makes every remembered session look gone (nothing is trimmed then).
- **A paste while a dialog is open no longer lands in the agent behind it.**
- **Codex panes restore from a named workset** (they were saved, then refused).
- **A stopped mirror cuts the connections it had already accepted** and releases
  its port; a non-ASCII token is just a wrong token.
- Shift/Ctrl + Backspace, Tab and Space reach the agent on kitty-protocol
  terminals (they were dropped).
- Leaving a full-screen (alternate) view repaints the pane; a drag selection
  carried from scrollback down to the live bottom copies all of its lines.
- The preview refreshes after a favorite / hide / rename and after a
  "no sessions match" message.
- Menu `u` no longer asks "open elsewhere?" for every out-of-scope pane, and an
  expired pane counts as skipped, not as awaiting confirmation.
- A workset saves when a pane title contains a tab character.
- `--hide` / `--favorite` accept the 8-character id `--table` prints, and refuse
  an unknown or ambiguous one instead of reporting success.
- Requires `textual>=7.0` (the declared `>=0.50` never worked).
- `.githooks/pre-push` is executable, so the identity guard and test gate run.

### Changed (BREAKING — keymap v2)
- **One command menu, every action; no Shift+F-keys.** Shift/Ctrl/Alt+F-keys never
  reached saikai over PuTTY (default mode), Termius or zellij, and a modified F3 is
  a cursor-position report — so a third of the actions were unreachable there. Now
  every action is a letter in the menu, opened by `Space` in the list, **`Ctrl+]`
  from anywhere (inside a live pane too)** or `F9`. From a pane the menu acts on
  that pane's session. Lowercase = everyday, UPPERCASE = the stronger sibling
  (`x`/`X` close/close all, `n`/`N` new/new with the other agent, `c`/`C`
  /compact/checkpoint); `1`–`9` jump to tab N; `<` `>` `[` `]` repeat for half a
  second (tmux-style).
- **Unmodified F-keys, by frequency:** `F1` next pane needing you · `F2`/`F3` tabs ·
  `F4` list ⇄ pane · `F5` new session · `F6` zoom · `F7` copy mode · `F8` diff ·
  `F9` menu · `F10` close tab · `F12` mirror QR. F11 is left to the terminal.
- **`Ctrl+]` no longer returns to the list in one press** — press it twice, or `F4`.
- Mirror control is toggled with `c` on the F12 QR screen (was `Shift+F12`).
- New session has an **Agent row** (`[✻ claude] ⌬ codex`): switch with `F5` again,
  `↑` then `←/→`, or a click/tap; the last choice is remembered, menu `N` starts
  with the other agent.
- Every on-screen key hint (help, statusbar, toasts, the Agent row) is generated
  from the keymap in force, so a `[keys]` remap is reflected everywhere; `[keys]`
  can also give any menu-only action a direct key. Mirror buttons send action
  names instead of key names.

### Added
- **Claude and Codex side by side.** Codex CLI threads (experimental) join the one
  list (`⌬` beside `✻` when the list mixes providers), open with `codex resume` in a
  live pane next to your claude panes, and report their state from Codex's own
  screen, so "who needs you" covers both agents: `?` when Codex puts a numbered
  choice under its selection cursor (command approval, folder trust), `~` while it
  shows `esc to interrupt`. Start a NEW codex session from New session (`Shift+F8`,
  then `Shift+F8` again to switch agent); the pane links to its thread after your
  first prompt. Reads the codex 0.157+ rollout format, which no longer records user
  turns as `user_message` events. Reopening panes (`Shift+F4`, worksets) keeps each
  pane's agent, and summaries never spend `claude -p` on a codex thread.
  `[providers] codex = false` hides it all.
- **Sessions Claude deleted are still findable.** Claude Code removes
  `~/.claude/projects/**/<sid>.jsonl` once it is `cleanupPeriodDays` old — 30 days by
  default, swept at startup with no warning. The code and the git history survive
  that; the reasoning trail does not, and there is no official search over it either.
  saikai now keeps its own parsed record of every session it has seen, and recovers
  the sessions it never saw from `~/.claude/history.jsonl` — the one per-machine file
  Claude Code appends to and never prunes. They list as `-` **expired**: readable,
  searchable, sortable, favourite-able like any other row, and refused for resume with
  the reason (`claude --resume` on a deleted transcript just exits 1). `:expired`
  filters to them; State grouping gives them their own section. On the author's machine
  this turned 12 visible sessions into 74, back to December — 62 sessions that were
  unrecoverable a minute earlier.
  - No transcript is written, moved or resurrected, and a session whose transcript
    still exists is always served from the transcript.
  - No daemon and no database: the record is the `parsed/<sid>.json` saikai already
    wrote, now carrying the project dir that used to come from the file's path.
  - The cache sweep no longer prunes a record whose transcript is gone — that record
    is the last copy, so age-pruning it was the same silent data loss. Bounded by
    count (`[history] archive_max`, default 2000) instead.
  - `[history] archive = false` restores the previous behaviour exactly.

## [0.7.0] — 2026-09-06

### Added
- **Named worksets.** Press `Space` then `w` in the session list to save,
  rename, update, delete, or restore a named set of Claude panes. Saved session
  IDs and working directories survive pane closure and partial restoration.
  Previous-pane snapshots can be explicitly imported after preview.
- **Restoration preview.** Select individual entries, see unavailable folders,
  duplicate sessions and host mismatches, and retain the existing capacity,
  memory and open-elsewhere checks. Named snapshots use a durable data file
  with atomic writes, a bounded OS lock and revision conflict detection.

### Fixed
- Restore notifications distinguish queued launches, pending confirmation and
  skipped entries. Malformed previous-pane data no longer aborts restoration.
- Terminal error and blank rows render correctly with monochrome filters.
- Pre-push tests clear inherited Git repository variables so demo fixtures do
  not accidentally modify the repository being pushed.

### Changed
- **Next-attention moved from `Shift+F3` to `Shift+F1`** (`⇧F1`; the `␣a` leader and the
  mirror's `! Next` button are unchanged, as is the `attention` id you bind in `[keys]`).
  `Shift+F3` could never fire on a POSIX terminal: xterm spells F3-with-any-modifier
  `CSI 1;<mod>R`, and that final `R` is the cursor-position report, so Textual's parser
  consumed it as a DSR reply. It worked only on Windows (native key events) and on
  kitty-protocol terminals — which spell F3 `CSI 13;<mod>~` precisely to dodge the same
  collision — so the dead key hid in plain sight. A new test round-trips saikai's WHOLE
  F-key set through the terminal's own encoding and back through Textual's parser, so a
  future binding the terminal cannot deliver fails in CI instead of in your hands.

### Note for PuTTY users
- If Shift+F-keys do nothing, set **Terminal → Keyboard → "The Function keys and keypad"**
  to a mode that sends modifiers (**Xterm 216+**). PuTTY's older modes fold `Shift+Fn`
  onto the F11–F20 codes, which carry no modifier at all: multiplexers drop the F13+ ones
  outright (zellij 0.44 does) and the rest arrive as the WRONG key — `Shift+F2` lands as
  plain `F12` and opens the mirror QR. The `␣` leader (e.g. `␣p`, `␣a`) works in every
  mode.

## [0.6.3] — 2026-08-02

A pane is a terminal emulator, and this release finally treats it like one: the whole
input path is a single bounded VT tokenizer that dispatches modes, queries, notifications
and presentation in the order the child wrote them, instead of a stack of independent
scrubs. Plus a way to hand a file from a pane to your phone.

### Requires
- **Two new dependencies: `regex` and `rich`.** Run `uv sync` (or reinstall) before
  starting — without them the module still imports and then fails at first use with
  `TypeError: 'NoneType' object is not callable`. Note `uv sync` cannot replace
  `Scripts/saikai.exe` while saikai is running, so stop it first.

### Added
- **A bounded incremental VT tokenizer.** One parser retains only incomplete control
  strings, fails malformed or oversize input open as literal data, and dispatches in
  stream order — so APC, PM, SOS, DCS, OSC, CSI and C1 forms can no longer leak embedded
  controls or answer a query out of turn. A cancelled control string reaches nothing.
- **Grapheme-correct presentation.** Extended grapheme clusters (`regex` `\X`) with
  Rich's cell widths: a cluster occupies one leader cell plus as many continuation cells
  as Rich reports — not an assumed two — so pyte's cursor, the native cursor/IME anchor,
  CPR, selection and the browser mirror agree on combining marks, variation selectors,
  emoji modifiers, ZWJ sequences, keycaps, flags and wider conjuncts. The mirror installs
  the same width table over xterm.js.
- **MAIN and ALT are separate screen/stream pairs**, so switching buffers no longer
  destroys MAIN history or cursor state.
- **One persistent per-pane FIFO writer.** Every child input source — keys, paste, mouse,
  focus, terminal replies, mirror control — enqueues into it, accounted in encoded UTF-8
  bytes in O(1); no caller blocks in `pty.write()`.
- **Hand a file to your phone through the mirror.** Anything dropped in
  `~/.cache/saikai/outbox` appears in the mirror page's file panel and downloads from
  there, so claude can leave a pptx for you the moment it finishes and you pick it up
  later. Offering IS putting the file there, which is why it works with nobody at the
  keyboard. No request carries a path, only a name inside that one directory; files stop
  being served after 24h (they are not deleted), 512 MB each, three concurrent downloads
  counted apart from the screen stream, every transfer logged.

### Fixed
- **A watchdog false positive can no longer kill a healthy session, and the failures that
  caused it are gone.** The process-snapshot helper reported failure as an empty result,
  which the watchdog read as "the terminal is gone"; the failures themselves turned out
  to be our own ctypes race (`PROCESSENTRY32` defined per call while `kernel32`'s
  `argtypes` is process-wide shared state — measured 10864 of 10865 concurrent walks
  failing, 0 of 1773 after). Failure and emptiness are now distinct, a truncated snapshot
  counts as a failure, and one stable binding removes the race.
- **The mirror survives a bad frame, and a pane survives a bad chunk.** Both loops ran
  their body unguarded, so one raise froze every browser on its last frame or killed a
  pane and orphaned its claude.
- **Terminal state that was previously approximated**: RIS is a real hard reset applied at
  the reset position, saved mode state is restored, the software caret gets its DECSCUSR
  shape and keeps its cell width, Alt+punctuation is no longer dropped, and the pane
  reports an honest size.
- **The Primary DA reply stops claiming capabilities the pane lacks** (sixel, selective
  erase, macros, rectangular editing). Measured on-device: the caret tracking that the
  IME anchor depends on is driven by the WT identity in the child's env, not by this
  reply, so honesty costs nothing.
- **Blocking work stays off the UI thread** (clipboard fallbacks, the agent-kill batch,
  the new-session candidate walk), and process snapshots are shared with a short TTL
  instead of re-enumerating ~30 times a minute.
- **An abrupt exit explains itself**: unhandled exceptions on any thread land in
  `saikai.log` with their traceback, interpreter faults in `crash.log`, every clean exit
  logs `stop: exiting`, and leaving the screen without exiting is logged too — the app can
  keep running healthily with nothing visible, holding its panes and the mirror port.
- **A recycled pid can no longer get an unrelated process tree force-killed**, on either
  the agent-kill or the pane-reap path.
- **Panes start at their real size** rather than an 80x24 fallback, and a pane closed
  before its first layout no longer spawns a child nobody reaps.
- **A session parked on claude's agents view reports "Needs input"**, read from the view's
  own title counts.

### Changed
- The mirror's read token is 8 characters instead of 16; the strength comes from the hub's
  per-source lockout rather than the token length, and the write-key is unchanged.

## [0.6.2] — 2026-07-31

saikai closed itself mid-session and left the terminal unusable, and nothing on disk
said why. This release is the answer to that: the cause, the two reasons it was
invisible, and — from a first-principles audit of every path by which saikai can
suddenly die — the rest of the family it belonged to.

### Fixed
- **A watchdog false positive can no longer kill a healthy session.** The
  terminal-death watchdog reaps saikai's own tree when it can no longer find a shell
  ancestor, and "the walk found nothing" and "the walk did not run" were the same
  value: the snapshot helper returns `{}` for every failure, which the ancestor walk
  reports as 0, which the watchdog reads as "the terminal is gone". A transient
  `CreateToolhelp32Snapshot` failure — documented under heavy process churn, which is
  what a saikai with eleven panes produces — therefore counted as a confirmed terminal
  death, and two in a row killed every live pane. Failures now raise instead, so the
  watchdog's own "inconclusive → reset the streak" branch finally works; a truncated
  snapshot, or one that does not contain our own pid, counts as a failure too.
- **An abrupt exit no longer leaves the terminal broken.** Two separate reasons the
  cleanup never landed: the mode reset wrote to `sys.stderr`, which Textual replaces
  for the app's whole life with a capture whose `isatty()` returns True on purpose — so
  the mouse/paste/focus disables went to the app instead of the terminal, and a wheel
  scroll at the recovered prompt sprayed escape sequences. And nothing ever sent
  `?1049l`, so the shell prompt was drawn over the alternate screen with the scrollback
  out of reach. The reset writes to `sys.__stderr__` now, and the paths that bypass
  Textual's teardown leave the alternate buffer themselves.
- **An abrupt exit explains itself in the log.** Unhandled exceptions on the main
  thread AND in background threads (a pty reader, the mirror server, a reap — their
  deaths were completely silent) are written to `saikai.log` with their traceback,
  interpreter faults go to `crash.log` via faulthandler, and every clean exit logs
  `stop: exiting`, so a log that simply stops is now itself a signal. The watchdog
  logs when it arms, every miss, every NEAR miss — a session one poll from being
  reaped — and the kill decision.
- **Blocking work no longer freezes the UI.** The Windows clipboard fallback ran on the
  UI thread with no timeout, and it is reached exactly when another process holds the
  clipboard, i.e. when it is certain to block: the event loop stopped dead, with an
  external kill as the only way out. It and the macOS one are bounded now. The
  agent-kill batch (one `taskkill` per target, up to 10s each) moved to a worker that is
  joined at exit, and the new-session candidate walk (`git worktree list` plus up to 40
  directory stats) no longer runs inline.
- **A recycled pid can no longer get an unrelated process tree force-killed.** Nothing
  records `procStart` on Windows, so the agent-kill guard fell through to the image
  name — and `node.exe` is on the accepted list. On the machine this was found on, the
  only node.exe running belonged to Adobe, and the old check accepted it as our agent. A
  node now has to have a claude (or saikai) ancestor, and the pane's own reap records
  the child's start time at spawn and refuses a pid whose start time no longer matches.
- **A single bad frame no longer freezes the mirror for the rest of the session.** The
  drain thread is the only consumer of the ingest queue and its body was unguarded, so
  one raise ended it: attached browsers sat on their last frame forever while the local
  UI looked perfectly fine. Mirror problems now also reach `saikai.log`.
- **A single bad chunk no longer kills a pane and orphans its claude.** An exception
  escaping `_consume` ended the reader loop, which marked the pane dead — and a dead
  pane is forgotten, not killed, so its child outlived saikai untracked.
- **A pane no longer opens at the wrong size.** At mount a widget has no layout yet
  (measured: `size` is 0x0, with the real geometry arriving on the first Resize), so the
  child was spawned into an 80x24 PTY from the fallback: it drew its whole startup
  screen wrapped at 80 columns into a grid that was then resized, and pyte does not
  reflow. The start waits for the geometry now; an inactive tab, which never gets one,
  still starts on the fallback so its child renders and can be classified.
- **A pane closed before its first layout no longer spawns a child nobody reaps.**

### Changed
- **A session parked on claude's agents view reports "Needs input".** The view states
  its own aggregate in the OSC-0 title (`1 awaiting input · claude agents`), but with no
  title spinner and no permission prompt in the body every existing signal said idle —
  so a session where an agent was waiting for an answer sat in the Idle section. The
  counts in the title now decide: `N awaiting input` reads as needs-input and outranks
  the spinner, `N working` as running. Read from the title only, never the body:
  "Agents" occurs thousands of times in ordinary conversation text.
- **The mirror's read token is half as long** — 8 url-safe characters instead of 16, so
  the URL is 42 characters to type on a phone and its QR is sparser. The strength comes
  from the hub's own guessing budget rather than the token: a bad read token arms a
  per-source 30s lockout after 50 attempts, with the source normalised to an IPv6 /64 so
  rotation cannot dodge it. The write-key is unchanged and still never appears in a URL,
  file, QR or log.

### Known limitations
- The pid-identity guard is strong on Windows and Linux only. macOS/BSD have no cheap
  process-start-time source (a `ps` subprocess on the UI thread is exactly what this
  release removed elsewhere), so there it degrades to "cannot verify → proceed", which
  is what every platform did before. Windows is where pids are recycled aggressively
  AND where the reap is a blanket tree kill.

## [0.6.1] — 2026-07-30

A cross-terminal audit of the pane's own contract: what it tells a child it is, and
what it actually does. Every item is a place the two disagreed, so the symptom only
appeared on some hosts or under some children.

### Fixed
- **A multi-line paste could be submitted line by line.** A PTY read that ended on a
  CSI *intermediate* byte (the `$` of `\x1b[?2004$p`) was released instead of held, so
  saikai's DECRQM scanners matched neither half and the query went unanswered — a child
  that sets bracketed paste and then verifies it concluded the mode was unsupported.
  pyte's own parser spans the split, which is why nothing looked broken.
- **DECRQM no longer claims modes saikai does not implement.** The position-accurate
  overlay recorded *every* private mode a chunk carried, so a set-then-verify in one
  write was told "1 = set" for a mode nothing here honours, while the same query one
  read later correctly got "0 = not recognised".
- **The alt screen is detected in a combined DECSET.** A child that writes its whole
  entry at once (`\x1b[?1049;1002;1006h`) produced no boundary, so pyte's single buffer
  kept the pre-alt frame under the child's new UI. `AltScreenTracker` had a second copy
  of the same pattern; it now shares one.
- **Arrow keys follow the child's DECCKM state.** The pane always sent CSI while the
  mirror replays `?1h` into xterm.js, so the same arrow reached the child as `\x1bOA`
  from a browser and `\x1b[A` from the pane.
- **A dropped image is reported.** The pane answers DA1 byte-identically to Windows
  Terminal — which advertises sixel — and then drops every DCS, so a graphics payload
  vanished silently. It now says so once per pane.
- **Terminal remote-control sockets no longer reach a pane child.** kitty and alacritty
  were scrubbed by their identity variables while `KITTY_LISTEN_ON` and
  `ALACRITTY_SOCKET` went through, which let a child drive the real outer window
  (`kitten @`, `alacritty msg`); `KONSOLE_DBUS_*` was the same over D-Bus. Whole
  families are stripped now, as WezTerm's already was.
- **The list's viewport no longer flicks to the cursor row under load.** The
  cursor-scroll suppression closes on a queued callback, so a rebuild that starts
  before the previous one's callbacks drain opens a second window — and a boolean let
  the first window's end re-arm the second's pending scroll. It counts now.

## [0.6.0] — 2026-07-29

Live panes render a real terminal, and this release is mostly about making that
faithful and cheap on Windows Terminal: a pane no longer redraws itself wholesale on
every chunk, a frame can no longer mix two states of the child's screen, and the
widths in the model now match the widths on screen.

### Fixed
- **Rows in a pane no longer land out of place.** `render_line` took the pane lock
  once *per row* while Textual calls it in a per-row loop, and the reader installs a
  whole child frame atomically under that same lock — so one composited image could
  carry rows from two pyte generations (measured: 40 of 40 render passes torn). The
  positions were always right and the *contents* were stale, which is why nothing in
  the output stream explained it. The visible grid is now pinned once at the frame
  boundary and read lock-free.
- **Emoji no longer shift the rest of their row.** `⚠` is one column but `⚠`+VS16 is
  an emoji-presentation sequence that Rich — so Textual, so the terminal — draws in
  two, and the zero-width merge left the cluster owning one. Every glyph after it sat
  a column right and the row's tail spilled past the pane. Measured on a captured
  session: the rows carrying `⚠️` handed Textual a 98-cell row for a 97-cell pane.
- **The pane no longer oscillates while scrolling.** pyte erases per cell, so
  overwriting half a double-width glyph left the other half behind — a state no
  terminal can display. Rendering it forced a choice between eating a character and
  shifting the row, and a redrawing child alternated between the two. saikai now
  erases the whole glyph when either half is overwritten, as a real terminal does.
- **Copying with the mouse no longer corrupts the pane.** The same per-row read let
  `_scroll` and the freeze snapshot flip mid-frame, mixing pinned and live rows.
- **The session list no longer jumps back while you scroll it.** Three separate places
  moved the viewport during a rebuild: the rebuild itself (`clear()` zeroes `scroll_y`),
  a deferred restore that re-applied a pre-wheel position a frame later, and
  `move_cursor(scroll=False)`, which did not actually prevent scrolling. The user's
  scroll position is now owned state rather than a snapshot guarded by a timer —
  measured on the real app under constant rebuilds: 0 backwards jumps and full travel,
  where before most of the travel was lost.
- **A resize that changes nothing is ignored.** Textual re-posts `Resize` on any
  relayout, and each one dropped the pane's scrollback offset, dirtied every pyte line
  and sent the child `SIGWINCH`. A real session logged seven identical `36x97` resizes
  in eight seconds.
- **The native cursor no longer flickers over the list.** Frames are bracketed in DEC
  2026 synchronized output on Windows (Textual's Windows driver never probes for it),
  the list's mouse-hover repaint is gone, and the periodic anchor no longer re-asserts
  `?25h` on every tick.
- **IME anchoring follows the caret.** The anchor rides the repaint, freezes while the
  child is mid-frame, settles on the busy→idle transition, re-anchors when leaving
  scrollback and after a resize, and heals a drifted cursor-visibility state. The pane
  presents itself as Windows Terminal, keeping `WT_SESSION` so claude tracks the caret.
- **Terminal queries are answered like a terminal.** Primary and secondary DA, DECRQM
  with real mode state, DSR at the position the child asked from, in the order asked,
  once per split unit; DCS is scrubbed before pyte without leaking payloads or opening
  a deletion seam.
- **The PTY write path never blocks the UI thread.** Oversized writes go to the pane's
  writer thread, the input queue is bounded, a refused write is logged instead of
  vanishing, and a writer that fails to start no longer swallows the data it was given.
- **Panes flagged "needs input" again** for claude's resume and permission gates on the
  alt screen.
- **Quitting takes a deliberate double press.** A single `Esc` (or `Ctrl+C`) on the
  list quit saikai outright — too easy to fire by reflex (`Esc` interrupts claude in a
  pane; Claude Code itself exits only on a *second* `Ctrl+C`). The first press arms and
  shows a hint; a second within ~2.5s quits, and any other key disarms. `Esc` still
  leaves search / dropdown / pane → list as before.

### Changed
- **A pane repaints the rows that changed, not all of them.** pyte tracks per-line
  damage and saikai never read it; a spinner frame touches one or two rows out of
  thirty-six. Measured per pane during an agent-mode storm: 115–670 ms of UI thread per
  second before, 8–33 ms after. The traps this has to survive are listed in the
  rendering invariants — a cursor move dirties nothing, `resize` leaves out-of-range
  indices, a child scroll dirties everything.
- **The web mirror no longer forces a full-screen relayout per frame.** Its
  overflow-recovery repaint was the only `refresh(layout=True)` in the repository and
  fired on essentially every drain during a storm; it is now rate-limited, gated on a
  connected viewer, and asks for a repaint rather than a relayout. The statusbar also
  stopped requesting a layout pass on every update.

### Added
- **`SAIKAI_DIAG=1` captures the whole display picture in one run** — per-pane child
  bytes, what saikai wrote to the terminal, per-second render accounting, a scroll /
  focus / resize trail, rows whose rendered width disagrees with the pane (with the
  row's text), and an automatic model dump at the first such row. One directory per
  launch. `SAIKAI_FULL_REPAINT=1` and `SAIKAI_NO_SYNC=1` isolate the two riskiest
  behaviours in a single variable.
- **Documented rendering invariants and a debugging guide.**
  [ARCHITECTURE.md](docs/ARCHITECTURE.md#rendering-invariants) lists the five
  invariants with the symptom each produces when it breaks;
  [DEBUGGING.md](docs/DEBUGGING.md) covers reading the diagnostics, replaying a capture
  offline, attributing a defect to saikai or to the child, and what each instrument
  cannot distinguish.

### Known limitations
- **East Asian Ambiguous characters (`①`, and others) can overhang their cell.** Their
  width is not defined by the standard: the terminal advances one column while a CJK
  fallback font may draw two. This reproduces with claude in Windows Terminal *without*
  saikai, and inside saikai the model and the renderer agree on every one of the 639
  distinct non-ASCII characters in a captured session — so there is nothing for saikai
  to fix here.
- **claude's own transient renders show through.** Its spinner cycles, and its
  transcript briefly re-renders at a shifted offset; saikai reproduces the child's
  screen faithfully, including those.

> Releases 0.4.0 – 0.5.2 were tagged without CHANGELOG entries. This entry covers the
> work since 0.5.2 only; `git log v0.3.0..v0.5.2` is the record for that gap.

## [0.3.0] — 2026-06-15

### Added
- **Web mirror (opt-in).** saikai can mirror its live UI to a phone or another
  browser over the LAN — **off by default** and **token-authenticated**. It is
  **read-only** until you arm browser control at the terminal with `Shift+F12`;
  then the browser drives saikai by tap (select a row, sort a column), a
  single-finger swipe to scroll, an on-screen key bar, and a
  terminal-equivalent physical keyboard (arrows, Home/End, F-keys, Ctrl/Alt
  combos, `Ctrl+]` to leave a pane, `Ctrl+C` to interrupt claude). Launch shows a
  scannable QR code; press `F12` to bring it back.
- The mirror is **safe by construction**: only the local `Shift+F12` can enable
  control (a browser can never arm itself), control auto-disables after
  inactivity, a LAN bind stays read-only unless you also set
  `SAIKAI_MIRROR_ALLOW_LAN_INPUT=1`, the per-run write-key for input travels only
  over the authenticated stream (never the URL, QR, or logs), and the status bar
  shows a live connected-browser count with a toast on each connect. New env
  vars: `SAIKAI_MIRROR`, `SAIKAI_MIRROR_HOST`, `SAIKAI_MIRROR_PORT`,
  `SAIKAI_MIRROR_ALLOW_LAN_INPUT`.
- A shared fictional demo fixture now generates the public screenshots,
  deterministic headless GIF, and recording workspace without reading the
  caller's real HOME or Claude history.
- An isolated real-Claude recording guide and asciinema cast auditor reject
  private paths, credentials, identities, and unapproved demo projects before
  conversion.
- `docs/ARCHITECTURE.md` is now the canonical contributor reference for module
  boundaries, history semantics, PTY lifecycle, and concurrency invariants.

### Changed
- **The live-pane memory gate now reasons per-OS instead of projecting
  Windows' commit-charge model onto Linux/macOS.** Linux: commit headroom
  (`CommitLimit − Committed_AS`) is consulted only under strict overcommit
  (`vm.overcommit_memory=2`) — under the default heuristic mode the limit is
  not enforced and `Committed_AS` routinely exceeds it on a healthy machine,
  which read as negative headroom and falsely closed the gate. A new
  pressure check (`SAIKAI_MAX_MEM_PRESSURE`, default 10) reads Linux PSI
  (`/proc/pressure/memory` `some avg10`, the stall-time metric systemd-oomd
  acts on) and macOS's kernel pressure level (gates on *critical*), refusing
  a new pane when tasks are measurably stalling regardless of occupancy
  numbers. The memory-load high-water default is now 95 on Linux/macOS
  (85 stays on Windows): the POSIX load % is derived from the same
  availability figure as the physical floor, so the old shared default
  closed the gate while ~15% of RAM was still genuinely available.
- The public story now leads with a one-line "Mission control for Claude Code"
  value statement and the hero demo — which opens on the cross-project session
  list — with the `claude --resume` rationale moved just below.
- Help, Settings, and the READMEs explain the visual grammar consistently:
  title color groups context and ASCII symbols report state.
- Contributor-facing agent files are concise entrypoints instead of duplicate
  copies of the concurrency manual.

### Removed
- The incomplete global LLM cluster mode and its dangling UI/CLI controls.
- Internal launch-marketing notes and completed implementation plans from the
  public repository surface.

### Fixed
- The filter bar no longer mis-sizes: the Sort/Status/Age dropdowns are wide
  enough that long labels (e.g. "Alphabetically", "All time") no longer wrap,
  and the search box is capped so it does not expand to dwarf them.
- Claude Desktop session sync (`--sync-desktop`) derives its store location
  per-OS (macOS `~/Library/Application Support`, Linux XDG) instead of only the
  Windows path, so it no longer reports "not found" on macOS where Desktop runs.
- The mirror-URL host-clipboard copy on Linux tries `wl-copy` (Wayland), then
  `xclip`, then `xsel`, instead of assuming `xclip` is installed.
- Public docs, in-app marker help, contributor test commands, and CI now agree
  with the current marker semantics, terminal-support boundaries, and complete
  `tests/test_*.py` suite.
- **Tree mode no longer chains unrelated same-repo sessions into one long
  list.** Parent assignment treated "same cwd + recent" as kinship and scored
  a `main`↔`main` branch match as strong evidence, so in a single-repository
  history every session linked to its nearest predecessor. A parent now
  requires continuation evidence — a shared *feature* branch (`main`/`master`/
  detached `HEAD` count as no-information), or title/topic overlap — and
  sessions without such evidence stay roots. Genuine continuation chains
  (e.g. a series of sessions iterating on the same prompt) still nest.
- Help no longer claims that the Textual Last column is color-coded when it is
  rendered as plain text.

## [0.2.2] — 2026-06-13

### Fixed
- PyPI's project description now uses absolute GitHub URLs for the demo images,
  Japanese README, license, changelog, contribution guide, security policy, and
  third-party notices. PyPI does not resolve repository-relative Markdown links,
  so these links and images were broken on the initial 0.2.1 PyPI page.

## [0.2.1] — 2026-06-13

### Added
- PyPI is now the primary installation channel: `uv tool install saikai` or
  `pipx install saikai`. A release-triggered GitHub Actions workflow builds,
  verifies, and publishes the universal wheel and source distribution through
  PyPI Trusted Publishing.

### Changed
- User-facing documentation calls the Space prefix a command menu rather than
  presenting editor-specific "leader" terminology as a general TUI convention.
- The README documents why Space does not steal input from search fields,
  dropdowns, or live panes, its `Space Space` marking trade-off, and how to
  restore conventional Space-to-mark behavior.

### Fixed
- Command-menu choices now render with an explicit separator (`f → fav`) in
  both the delayed menu and `?` help instead of looking like misspelled commands
  such as `ffav`.
- The real-PTY backend smoke test now reports a skip, rather than a failure,
  when the platform PTY backend is intentionally unavailable.

## [0.2.0] — 2026-06-12

### Added
- **Keyboard-first by default.** `Space` (in the list) is now a leader key with
  a built-in mnemonic map — `Space f` favorite, `Space h` hide, `Space s` /
  `Space o` cycle the sort column / direction (previously mouse-only),
  `Space Space` batch-mark, and more; pausing after Space hints the full map and
  `?` always shows it live. `Alt+←/→` resizes the list/pane split from the
  keyboard (persisted like a drag). Configure via `[keys]`: `leader = "none"`
  disables, `leader_defaults = false` empties the map, single letters remap.
- **Japanese documentation**: full `README.ja.md`, cross-linked from the
  English README.

- **In-app Settings** on `Space ,`: list options (Group / Sort / Status / Age /
  Tree / Cluster) editable in place and applied instantly; every config.toml /
  env knob shown read-only with its resolved value and source; `e` opens
  config.toml in your editor (created from the template when absent).

### Changed
- **The key system is now "learn three things":** (1) keys you already know
  (`↑↓ ⏎ / Tab ? Esc`), (2) `Space` = the menu — shown in the footer as
  `␣ Menu`, arms from any non-typing widget, and pops up the family-grouped
  map when you pause, (3) `Ctrl+]` = pane → list. `Esc` now means "leave the
  current context" (search/dropdown → list, list → quit) — with the bar
  visible by default a single `Esc` quits again; `␣/` is the deliberate bar
  toggle. F-keys remain as compatibility aliases, listed only in `?`.
- **The filter bar (search + Group/Sort/Status/Age dropdowns) is visible by
  default** — the dropdowns are how the grouping/sorting features get
  discovered, and hidden-until-`/` meant nobody found them. `Space /` toggles
  the bar and that choice persists. The table still owns focus on launch, so
  the leader and search-as-you-type are unchanged.
- **Grouping defaults to State and sorting defaults to Recency descending.**
  The initial view prioritizes sessions needing input / running now, then what
  was touched most recently. Explicit persisted choices still win.
- **The leader hint is now which-key style:** it fires only when you hesitate
  (0.6 s after `Space`), every time, and shows the map grouped into
  Session / View / Panes families instead of one alphabetical line. `?` help
  renders the same grouped map, leads with the leader letters (`␣f`, `␣h`, …)
  and compacts the aliases to `⇧F7`-style notation.
- **Calmer chrome, lower learning load:** the footer shows only the four core
  keys (`⏎` `Tab` `?` `Esc`) — everything else lives in `?` help and the
  leader hint; the status bar drops the OFF-state noise, keeps Sort/Group
  visible, and gains a standing `␣ leader · ? keys` breadcrumb.
- Date group headers are locale-neutral English (`Jun 11`, `2025-12-03`)
  instead of Japanese (`6月11日`).
- README screenshots show grouping, the sort indicator, and a pinned favorite,
  so the table features are visible at a glance.

### Fixed
- Extracted agent-specific launch capabilities into `saikai_provider.py`.
  Claude remains the integrated provider; a non-selectable Codex contract
  validates the extension boundary without overstating support.
- Claude history discovery now respects `CLAUDE_CONFIG_DIR`.
- Missing or not-yet-created provider history roots now scan as empty instead
  of crashing.
- The split-live PTY widget is now agent-neutral and accepts an injected status
  classifier while retaining the previous `ClaudeTerminal` import alias.
- CI now installs and smoke-tests the real PTY backend on Windows, Linux, and
  macOS. Local macOS clipboard copy uses `pbcopy` before OSC-52 fallback.
- Modified navigation keys such as Ctrl/Alt+Arrow are forwarded to split-live
  children using xterm-compatible sequences.
- Config values shown by Settings / `--print-config` now match runtime:
  `summary.model` and `keys.release` are applied, while `split_ratio` and
  `scrollback_lines` are included in the resolved-settings list.
- A custom leader key no longer leaves `Space` acting as a second hidden leader.
- `--reset-options` now forgets only saved CLI scope defaults and preserves the
  split ratio and filter-bar visibility.
- Automatic `--permission-mode auto` is now disabled by default and requires
  explicit `[launch] auto_permission=true` / `SAIKAI_AUTO_PERMISSION=1`.
- **Linux/macOS: quitting (`Esc` / `Ctrl+C`) or closing a tab (`F10`) with a
  live pane open hard-froze saikai.** ptyprocess buffers the PTY master fd in an
  `io.BufferedRWPair`: the background reader blocks in `read()` holding the
  buffer lock, and `pty.close()` — which saikai called on the UI thread — takes
  that same lock before the child is signalled, deadlocking the UI forever. The
  POSIX kill path now only posts signals (SIGHUP/SIGTERM to the process group,
  the `taskkill /T` analog) from the UI thread and runs the blocking close on a
  tracked reaper thread, with SIGKILL escalation. Windows was never affected
  (pywinpty's close cancels console I/O natively).

## [0.1.0] — 2026-06-11

Initial public release. Developed pre-release under the working name `recap`;
published as **saikai** (再開, "resume") because `recap` was already taken on
PyPI. Everything uses the new name: the modules (`saikai.py` /
`saikai_terminal.py`), the `saikai` command, all `SAIKAI_*` environment
variables, and the config directory.

### Added
- **Session browser** for Claude Code: scans `~/.claude/projects` and shows past
  sessions in a searchable, sortable, groupable table (by Date / Project / State),
  with per-session markers (open / active / recent / favorite / hidden) and an
  optional one-line title.
- **Split-live (default):** host live `claude` panes beside the list, switch via
  tabs, and see each pane's status at a glance (busy / waiting-for-input / idle).
  Includes snapshot + restore of the open pane set (`Shift+F4`), saikai-owned
  drag-selection copy from a streaming pane, and a memory-pressure-aware gate on
  how many panes may open. Opt out with `SAIKAI_SPLIT_LIVE=0`.
- **Configurable layout & colour:** draggable list/pane divider (position
  persisted), `display.color_by` to tint titles by project / worktree / topic /
  none, and category (group-header) rows that the cursor skips over.
- **TOML config** (`--init-config` / `--print-config`) with `env > config >
  default` precedence for every `SAIKAI_*` knob; cross-platform config location
  via `platformdirs`.
- **Remappable key bindings** plus an opt-in leader/prefix mode.
- **Optional LLM summaries** (off by default; opt in via config / env).
- **Cross-platform PTY:** ConPTY on Windows, POSIX PTY on Linux/macOS, with a
  per-OS system-memory gate; graceful list-only fallback when PTY deps are absent.

### Fixed
- Windows clipboard copy (freeze-copy + `F9` copy-prompt) now uses the Win32
  `CF_UNICODETEXT` API, so multibyte text (CJK / emoji) no longer garbles under a
  UTF-8 console code page.

[Unreleased]: https://github.com/m-morino/saikai/compare/v0.2.2...HEAD
[0.2.2]: https://github.com/m-morino/saikai/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/m-morino/saikai/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/m-morino/saikai/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/m-morino/saikai/releases/tag/v0.1.0
