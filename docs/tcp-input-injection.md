# Driving the game via the TCP debug server

The framework's `RelWithDebInfo`/`Debug` builds expose a TCP debug server
(`[runtime] debug_port` in `game.toml`, `4470` here) implementing the
protocol documented in `psxrecomp/TCP_COMMANDS.md`: JSON over newline, one
object per line, response on the same connection.

This is far more reliable than simulating keystrokes at a real game window
(no window focus issues, no timing races with a screen-capture tool) and is
how the screenshots in `docs/screenshots/` were captured and the game was
navigated from the title screen into a real duel, entirely headless from
the controlling process's point of view.

**Caveat found in practice:** this server closes the connection after one
request/response — reusing a single socket for a second command raises
`ConnectionAbortedError` on the client. Reconnect per call (see
`tools/psx_dbg.py`, a minimal reconnect-per-call client used for this).

## Key commands used

- `ping` — liveness check. Replies `{"ok":true,"pong":true,"io_thread":true}`.
- `screenshot path=<file>` (alias `screenshot_file`) — writes a PNG of the
  current native-resolution display and returns `{path,width,height}`.
- `press buttons=<hex> frames=<N>` — hold the given PS1 pad-button word for
  `N` frames, auto-releasing after. `buttons` is the **raw inverted SIO pad
  word** (0 = pressed), not a "positive" bitmask — see the table below.
- `set_input buttons=<hex>` / `clear_input` — lower-level: set an override
  that holds until explicitly cleared (used instead of `press` for very
  short taps in this session, always paired with an explicit `clear_input`
  right after).
- `pad_status` — current pad word(s) plus any active override, useful to
  sanity-check a `press`/`set_input` call actually landed.

## PS1 digital pad bit assignments (from `runtime/src/main.cpp`)

All bits are **1 = released, 0 = pressed** (standard PS1 SIO polarity). To
press a single button, AND its bit out of `0xFFFF`.

| Button | Bit | Mask | "pressed" word (`0xFFFF & ~mask`) |
|---|---|---|---|
| Select | 0 | `0x0001` | `0xFFFE` |
| L3 | 1 | `0x0002` | `0xFFFD` |
| R3 | 2 | `0x0004` | `0xFFFB` |
| Start | 3 | `0x0008` | `0xFFF7` |
| Up | 4 | `0x0010` | `0xFFEF` |
| Right | 5 | `0x0020` | `0xFFDF` |
| Down | 6 | `0x0040` | `0xFFBF` |
| Left | 7 | `0x0080` | `0xFF7F` |
| L2 | 8 | `0x0100` | `0xFEFF` |
| R2 | 9 | `0x0200` | `0xFDFF` |
| L1 | 10 | `0x0400` | `0xFBFF` |
| R1 | 11 | `0x0800` | `0xF7FF` |
| Triangle | 12 | `0x1000` | `0xEFFF` |
| Circle | 13 | `0x2000` | `0xDFFF` |
| Cross | 14 | `0x4000` | `0xBFFF` |
| Square | 15 | `0x8000` | `0x7FFF` |

Example (Python, reconnecting per call — see `tools/psx_dbg.py`):

```python
send("press", buttons=0xBFFF, frames=5)   # tap Cross for 5 frames
send("clear_input")
send("screenshot", path="C:/tmp/shot.png")
```

## What was confirmed reachable this way

Konami splash -> title screen ("PUSH START BUTTON") -> name entry (virtual
keyboard) -> intro cutscene with dialogue -> Town Plaza hub (free navigation)
-> a card/shop screen -> **a real duel** (LP 8000 vs LP 8000, 5-card hand
with real card art/stats, a monster successfully placed onto the field in
response to a `press`). See `docs/screenshots/` for the full sequence and
the main `README.md` Status table.
