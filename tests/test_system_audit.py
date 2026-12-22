"""Regressions for the 2026-12 whole-system audit. Each test names the finding
it pins and fails on the code as it was before the fix.

Run:  python tests/test_system_audit.py
"""
import json
import os
import socket
import sys
import tempfile
import time
import types
from pathlib import Path

# Point saikai at a throwaway home BEFORE importing it.
_FAKE_HOME = Path(tempfile.mkdtemp(prefix="saikai-audit-test-"))
for _var in ("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME"):
    os.environ[_var] = str(_FAKE_HOME)
os.environ.pop("SAIKAI_CONFIG", None)
os.environ.pop("CLAUDE_CONFIG_DIR", None)
os.environ["SAIKAI_SUMMARIZE_ENABLED"] = "0"

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import saikai
import saikai_mirror
import saikai_terminal as rt
from saikai_workset_ui import build_restore_rows
from saikai_workspace import ResumeTarget, WorksetEntry, WorkspaceStore, Workset
from dataclasses import replace


def _record(sid: str, proj: Path, **extra) -> None:
    saikai.PARSED_DIR.mkdir(parents=True, exist_ok=True)
    rec = {"first_ts": "2026-01-01T00:00:00.000Z", "last_ts": "2026-01-02T00:00:00.000Z",
           "real_msgs": ["a prompt long enough"], "cwd": "/home/me/app",
           "origin_cwd": "/home/me/app", "project_name": proj.name, "mtime": 1.0}
    rec.update(extra)
    (saikai.PARSED_DIR / f"{sid}.json").write_text(json.dumps(rec), encoding="utf-8")


def test_project_dir_matches_underscore_space_and_non_ascii():
    """#audit-projdir-encode: Claude turns every non-alphanumeric into '-'."""
    root = saikai.PROJECTS_ROOT
    base = _FAKE_HOME / "w"
    for name in ("my_project", "sp ace", "日本語"):
        (base / name).mkdir(parents=True, exist_ok=True)
    (root / saikai._encode_project_dir(str(base.resolve()))).mkdir(parents=True, exist_ok=True)
    for name in ("my_project", "sp ace", "日本語"):
        cwd = (base / name).resolve()
        want = root / saikai._encode_project_dir(str(cwd))
        want.mkdir(parents=True, exist_ok=True)
        got = saikai.find_project_dir(cwd)
        assert got == want, (name, got)          # was: the ancestor's dir
    home_enc = saikai._encode_project_dir(str(Path.home()))
    assert "_" not in home_enc
    assert saikai.project_short(home_enc + "-projects-x") == "projects-x"


def test_pane_title_is_one_printable_line_and_the_workset_saves():
    """#audit-title-ctrl: a TAB in the first message failed the whole save."""
    title = saikai._pane_title({"real_msgs": ["fix this:\tfoo\r\n bar"], "ai_title": ""},
                               "abcdefgh-0000")
    assert title == "fix this: foo bar", repr(title)
    store = WorkspaceStore(_FAKE_HOME / "ws-title.json")
    entry = WorksetEntry("e1", "host", str(_FAKE_HOME), "claude",
                         ResumeTarget("id", "11111111-1111-4111-8111-111111111111"), title)
    state = store.initialize()
    store.update(state.revision,
                 lambda st: replace(st, worksets=(Workset("w1", "set", (entry,)),)))


def test_codex_workset_entries_are_restorable():
    """#audit-workset-codex: saved as codex, then refused at restore."""
    entry = WorksetEntry("e1", "host", str(_FAKE_HOME), "codex",
                         ResumeTarget("id", "22222222-2222-4222-8222-222222222222"), "t")
    rows = build_restore_rows((entry,), "host", frozenset(), frozenset(), 4)
    assert rows[0].disposition == "ready", rows[0]


def test_memory_of_another_config_root_is_not_expired_here():
    """#audit-memory-root: account A's sessions showed as "deleted" under B."""
    proj = saikai.PROJECTS_ROOT / "-home-me-app"
    proj.mkdir(parents=True, exist_ok=True)
    ours, theirs, legacy = ("aaaa1111-0000-4000-8000-000000000001",
                            "bbbb1111-0000-4000-8000-000000000002",
                            "cccc1111-0000-4000-8000-000000000003")
    _record(ours, proj, projects_root=str(saikai.PROJECTS_ROOT))
    _record(theirs, proj, projects_root=str(_FAKE_HOME / "other-account" / "projects"))
    _record(legacy, proj)
    got = {s["id"] for s in saikai.load_expired_sessions(set())}
    assert ours in got and legacy in got and theirs not in got, got
    for sid in (ours, theirs, legacy):
        (saikai.PARSED_DIR / f"{sid}.json").unlink()


def test_unreadable_projects_root_claims_nothing_expired_and_trims_nothing():
    """#audit-memory-root: an iterdir failure read as "everything was deleted"."""
    proj = saikai.PROJECTS_ROOT / "-home-me-app"
    sid = "dddd1111-0000-4000-8000-000000000004"
    _record(sid, proj)
    real = saikai.PROJECTS_ROOT

    class _Broken(type(real)):
        def iterdir(self):
            raise PermissionError("unmounted")
    saikai.PROJECTS_ROOT = _Broken(str(real))
    try:
        assert saikai._live_transcript_sids() is None
        assert saikai.load_expired_sessions(set()) == []
        cap, saikai._archive_max = saikai._archive_max, lambda: 0
        try:
            saikai._sweep_cache_litter()
        finally:
            saikai._archive_max = cap
        assert (saikai.PARSED_DIR / f"{sid}.json").exists()
    finally:
        saikai.PROJECTS_ROOT = real
        (saikai.PARSED_DIR / f"{sid}.json").unlink(missing_ok=True)


def test_hide_and_favorite_take_the_short_id_the_table_prints():
    """#audit-cli-sid-prefix: an 8-char id "succeeded" and changed nothing."""
    proj = saikai.PROJECTS_ROOT / "-home-me-app"
    proj.mkdir(parents=True, exist_ok=True)
    full = "eeee2222-0000-4000-8000-000000000005"
    (proj / f"{full}.jsonl").write_text("{}\n", encoding="utf-8")
    assert saikai._resolve_sid_arg(full[:8], saikai.HIDDEN_FILE) == full
    assert saikai._resolve_sid_arg(full, saikai.HIDDEN_FILE) == full
    for bad in ("zzzzzzzz", ""):                      # unknown / ambiguous
        (proj / "eeee2222-0000-4000-8000-000000000006.jsonl").write_text("{}\n")
        try:
            saikai._resolve_sid_arg(bad or "eeee2222", saikai.HIDDEN_FILE)
        except SystemExit as e:
            assert e.code == 1
        else:
            raise AssertionError("must refuse " + repr(bad))


def test_modified_backspace_tab_space_reach_the_child():
    """#audit-modified-bs-tab-space: these keys encoded to None (dropped)."""
    enc = rt.encode_key
    assert enc("shift+backspace", None) == "\x7f"
    assert enc("ctrl+backspace", None) == "\x08"
    assert enc("shift+space", None) == " "
    assert enc("ctrl+tab", None) == "\t"
    assert enc("shift+backspace", None, kitty_flags=1) == "\x1b[127;2u"
    assert enc("ctrl+backspace", None, kitty_flags=1) == "\x1b[127;5u"
    assert enc("ctrl+tab", None, kitty_flags=1) == "\x1b[9;5u"
    # unchanged neighbours
    assert enc("shift+tab", None) == "\x1b[Z" and enc("backspace", None) == "\x7f"
    assert enc("ctrl+space", None) == "\x00"


def _term(rows: int, cols: int):
    t = rt.AgentTerminal(["agent"], status_classifier=lambda a, b: "idle")
    t._create_screen_pair(rows, cols)
    t._marshal = lambda cb: cb()
    t._update_status = lambda s: None
    return t


def test_leaving_the_alternate_screen_repaints_every_row():
    """#audit-alt-exit-dirty: MAIN stayed clean, so ALT rows stayed on screen."""
    t = _term(6, 20)
    t._consume("\r\n".join("MAIN%d" % i for i in range(5)))
    t._main_screen.dirty.clear()
    t._consume("\x1b[?1049h\x1b[H" + "\r\n".join("ALT%d" % i for i in range(6)))
    t._main_screen.dirty.clear()
    t._consume("\x1b[?1049l")
    assert set(range(6)) <= set(t._main_screen.dirty), set(t._main_screen.dirty)


def test_selection_rows_above_the_live_view_read_scrollback():
    """#audit-sel-above-live: an anchor carried above row 0 copied nothing."""
    t = _term(6, 20)
    t._consume("".join("L%02d\r\n" % i for i in range(30)))
    scr = t._screen
    hist = scr.history.top
    assert len(hist) >= 11
    before = len(scr.buffer)
    with t._lock:
        row = t._buf_for_row(scr, 0, -1)
        far = t._buf_for_row(scr, 0, -(len(hist) + 5))
    assert row is hist[-1] and far is None
    assert len(scr.buffer) == before            # no phantom row invented
    t._scroll = 0
    t._sel_anchor, t._sel_head = (-3, 0), (0, 3)
    text = t._extract_selection().split("\n")
    assert len(text) == 4 and all(x.startswith("L") for x in text), text


def test_stopped_mirror_cuts_connections_it_already_accepted():
    """#audit-mirror-stop: a keep-alive socket kept reading files after stop."""
    outbox = _FAKE_HOME / "outbox"
    outbox.mkdir(exist_ok=True)
    (outbox / "secret.txt").write_text("SECRET", encoding="utf-8")
    hub = saikai_mirror.MirrorHub("tok123", outbox=str(outbox))
    port = hub.serve()

    def req(sock, path):
        try:
            sock.sendall(f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\r\n".encode())
            sock.settimeout(2)
            return sock.recv(65536)
        except OSError:
            return b""
    s = socket.create_connection(("127.0.0.1", port))
    try:
        assert b" 200 " in req(s, "/files?token=tok123")[:20]
        hub.stop()
        time.sleep(0.2)
        after = req(s, "/file/secret.txt?token=tok123")
        assert b"SECRET" not in after and b" 200 " not in after[:20], after[:80]
        assert hub._control_enabled is False
    finally:
        s.close()
    try:                                         # and the port is released
        socket.create_connection(("127.0.0.1", port), timeout=1).close()
    except OSError:
        pass
    else:
        raise AssertionError("listening socket still open after stop()")


def test_non_ascii_token_is_just_a_wrong_token():
    """#audit-mirror-nonascii: compare_digest raised TypeError on such input."""
    assert saikai_mirror._ct_equal("あ", "tok123") is False
    assert saikai_mirror._ct_equal("tok123", "tok123") is True


def test_expired_open_is_refused_not_pending():
    """#audit-restore-count: a bare return read as "awaiting confirmation"."""
    src = Path(saikai.__file__).read_text(encoding="utf-8")
    at = src.index("if self._expired_block(sid):", src.index("def _open_or_attach_live"))
    assert "return False" in src[at:at + 200].split("\n")[1], src[at:at + 200]


def test_pilot_paste_while_a_dialog_is_open_stays_out_of_the_pane():
    """#audit-paste-modal: a paste under Help landed in the agent behind it."""
    try:
        from textual.app import App
        from textual import events
    except Exception:
        print("SKIP test_pilot_paste_while_a_dialog_is_open_stays_out_of_the_pane")
        return
    import asyncio
    proj = saikai.PROJECTS_ROOT / "-home-me-app"
    proj.mkdir(parents=True, exist_ok=True)
    recs = [{"type": "user", "timestamp": "2026-06-12T00:01:00.000Z", "cwd": "/home/me/app",
             "message": {"content": "demo prompt long enough to count"}}]
    (proj / "ffff3333-0000-4000-8000-000000000007.jsonl").write_text(
        "\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    facts: dict = {}

    def fake_run(self, *a, **kw):
        async def go():
            async with self.run_test(size=(110, 30)) as pilot:
                await pilot.pause(0.4)
                if type(self.screen).__name__ == "MirrorScreen":
                    await pilot.press("escape")
                pasted = []
                fake = types.SimpleNamespace(paste_text=pasted.append, focus=lambda: None)
                self._visible_terminal = lambda: fake
                self.on_paste(events.Paste("on the list"))
                facts["list"] = list(pasted)
                self.action_help()
                await pilot.pause(0.3)
                facts["modal"] = len(self.screen_stack) > 1
                self.on_paste(events.Paste("under a dialog"))
                facts["after"] = list(pasted)
        asyncio.run(go())

    orig_run, App.run = App.run, fake_run
    orig_argv = sys.argv
    try:
        sys.argv = ["saikai", "--all"]
        saikai.main()
    finally:
        App.run = orig_run
        sys.argv = orig_argv
    assert facts.get("list") == ["on the list"], facts
    assert facts.get("modal") and facts.get("after") == ["on the list"], facts


if __name__ == "__main__":
    for _name, _fn in list(globals().items()):
        if _name.startswith("test_") and callable(_fn):
            _fn()
            print("PASS", _name)
    print("OK test_system_audit")
