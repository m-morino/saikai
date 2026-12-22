# saikai — STATUS

Current state, open threads, and next steps. Architecture and invariants live in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); this file is what changes week to week.

## 2026-12-22(Tue) — whole-system audit

- Audit of all five areas at `feature/keymap-v2` 8fbe94b (5 auditors + 5 verifiers):
  22 confirmed, 3 plausible, 1 refuted.
- **`fix/system-audit-2026-12`** (worktree `~/projects/saikai-audit`, based on
  `feature/keymap-v2`): the 7 priority + 8 medium findings fixed, regressions in
  `tests/test_system_audit.py`. See CHANGELOG "Fixed (whole-system audit)".
- Still open from that audit (low):
  - a name/favorite given to a new codex pane before its first prompt is lost at re-key;
  - `saikai --here` exits in a folder that only has Codex threads;
  - menu `c` (/compact) does nothing from the list (menu `C` works);
  - toasts with a literal "(F10)" / "K" ignore a `[keys]` remap;
  - `_is_real_user_msg` drops prompts that contain `# Plan`-style headings;
  - mirror: unauthenticated peers can hold all 48 connection slots; connect/disconnect
    churn stacks toasts;
  - README: mirror TLS default is described as off (it is on), old keys in places;
  - `scripts/make_demo_gif.py` / `make_screenshots.py` still press keymap-v1 keys
    (to be redone with the demo video);
  - Windows: a summarizer / `$EDITOR` path with spaces cannot be given;
  - a shrinking resize overwrites the child's saved cursor (DECSC).

## 2026-10-22(Thu)

### In flight
- **`feature/codex-parallel`**: Claude and Codex panes side by side (not pushed yet).
  - C1: codex threads in the list; Enter → `codex resume` in a pane.
  - Status classifier built from real codex-cli 0.163.0 screens
    (`tests/fixtures/codex_screens_0163.json`).
  - New codex session: F5, Agent row (or menu N). The pane starts
    under a `codex-new-…` placeholder and is re-keyed to the thread once codex
    writes its rollout, which happens after the first prompt.
  - Review fixes (5-angle audit, 2026-10-22):
    - a pane still mounting is no longer dropped as closed;
    - `!`/done state moves with the re-key;
    - open-panes and worksets record the provider, so a restored codex pane no
      longer runs `claude --resume <thread>`;
    - no `claude -p` titles for codex threads;
    - a `› 1. …` prompt echoed in history is no longer read as a choice.
  - CI green on Windows/macOS/Linux (workflow_dispatch run 39833549208). Not yet
    verified on a real Windows machine with a real `codex.cmd` (npm) / Windows codex TUI.
  - Branch pushed to origin. Waiting for: approval of the UI screenshots, then
    merge to master.

- **`feature/keymap-v2`** (from codex-parallel): keymap redesign (2026-10-23).
  Design: one command menu (Space / Ctrl+] / F9) holds every action; unmodified
  F-keys only; key hints generated from the live keymap; mirror buttons send action
  ids. Design doc from the expert pass:
  scratchpad `keymap-design.md` (not in the repo). Waiting for: UI screenshot
  approval. Not done (phase 2): mirror "Menu" as a tappable letter sheet.

### Not done for codex
- `!` reply-due on dormant codex threads, open-elsewhere detection, checkpoint.
- Two new codex panes in the same folder before either prompt: the matcher refuses
  to guess, so neither is re-keyed. They still work, but only as placeholders.

### Backlog
- `feature/remote-roots` is FROZEN (2026-10-23): Claude Code's own Remote Control
  covers reaching other machines; not merged. Its IME commit is superseded in master.
- Live state from `claude agents --json` (positioning audit, 2026-08).
- Release session memory (`#session-memory`, pushed, not released).
- Claude Desktop–style multi-pane split view (future).
