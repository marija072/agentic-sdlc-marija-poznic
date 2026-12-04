# Module 6 — Integrated Verification

## Verification scope

Date: 2026-12-04

Verified integration commit: `f398302`
Application deployment commit: `b071d92`

The integrated Minesweeper application was verified in two desktop
environments:

- Native Python 3.12 with Tkinter on Ubuntu 22.04.
- Containerized Python 3.12 with Tkinter on Ubuntu/XWayland,
  using the secure launcher defined by BOARD-INFRA-001.4.

Headless automated tests were executed separately from the application
container.

## Automated regression results

| Environment | Passed | Skipped | Failed | Duration |
|---|---:|---:|---:|---:|
| Native desktop | 92 | 0 | 0 | 8.95 s |
| Headless Docker | 56 | 36 | 0 | 1.15 s |

Commands:

    RUN_TKINTER_TESTS=1 python -m pytest tests/ -q
    docker run --rm kata-tests-precommit

The 36 desktop cases are intentionally skipped in the headless
environment and passed in the native desktop environment.

The deferred GAME-FE-004.1-S1 verification was completed in
commit f398302. All 12 post-game input combinations use actual
Tkinter mouse events in the existing automated test.

## Manual desktop verification

Deterministic mine layouts were established through temporary
test fixtures outside the repository. The existing production
Game Logic and User Interface components were used without
modifying application behavior.

All player interactions were performed manually using the mouse.
For containerized fixture sessions, the existing secure launcher
was reused with a temporary Python entry-point override.
Production source files, image contents, display authorization,
and container isolation settings were not modified.

Coordinates below use zero-based row and column indices.

| Session | Board | Mine coordinates | Native | Docker desktop |
|---|---|---|---|---|
| A | 3x3 | (1,1) | Pass | Pass |
| B | 3x3 | (0,0) | Pass | Pass |
| C | 4x4 | (0,0), (0,3) | Pass | Pass |
| D - LOST | 3x3 | (1,1), (2,2) | Pass | Pass |
| D - WON | 3x3 | (1,1), (2,2) | Pass | Pass |
| E | 3x5 | (0,1), (2,4) | Pass | Pass |
| F | 4x5 | (0,0), (0,2) | Pass | Pass |
| G - WON | 3x4 | (1,1), (2,2) | Pass | Pass |
| G - LOST | 3x4 | (1,1), (2,2) | Pass | Pass |

### Session observations

- A: Numbered-cell reveal, flag placement and removal,
  flagged-cell reveal rejection, revealed-cell input filtering,
  and sequential reveal leading to a win without flagged mines.
- B: A single zero-count reveal exposed all eight safe cells,
  displayed their counts, and produced a win.
- C: Cascade revealed 12 safe cells and stopped at numbered
  boundaries. The first row remained hidden. Revealed zero,
  hidden, and flagged cells were visually distinguishable.
- D - LOST: Both mines became visible after a loss.
  Previously revealed and flagged safe cells retained their states.
  All six post-loss mouse-action combinations were ignored.
- D - WON: All safe cells were revealed. An unflagged mine and
  a flagged mine remained concealed. All six post-win
  mouse-action combinations were ignored.
- E: Rectangular board dimensions, correct coordinate mapping,
  mixed mouse input, and preservation of previous moves.
- F: Hidden, flagged, and revealed cells were distinguishable.
  After loss, the previously flagged mine became visible,
  while the flagged safe cell remained flagged.
- G - WON: A complete game using default dimensions ended
  in a win. New Game reset the board in the same application
  window and accepted subsequent flag actions.
- G - LOST: An independent complete game using default
  dimensions ended in a loss. New Game reset the board in
  the same window and accepted subsequent flag actions.

No crashes, freezes, or perceptible interaction delays were
reported during these manual sessions.

## Scenario traceability

| Scenario | Verification evidence |
|---|---|
| GAME-STORY-001-S1 | Native startup test and desktop startup observations |
| GAME-STORY-001-S2 | G - WON and G - LOST |
| GAME-FE-001.1-S1 | Initial hidden-board observations and desktop tests |
| GAME-FE-001.2-S1 | G - WON and G - LOST |
| GAME-STORY-002-S1 | A |
| GAME-STORY-002-S2 | B |
| GAME-STORY-002-S3 | C |
| GAME-STORY-002-S4 | D - LOST |
| GAME-STORY-002-S5 | A |
| GAME-STORY-002-S6 | Independent G - WON and G - LOST sessions in both environments |
| GAME-FE-002.1-S1 | A |
| GAME-FE-002.1-S2 | B and C |
| GAME-FE-002.2-S1 | D - LOST and F |
| GAME-FE-002.3-S1 | A, B, D - WON and G - WON |
| GAME-INFRA-002.2-S1 | Manual cascade observations and automated synchronous-call verification |
| GAME-STORY-003-S1/S2/S3 | A |
| GAME-FE-003.1-S1/S2 | A and automated call-boundary tests |
| GAME-STORY-004-S1 | D - WON and D - LOST |
| GAME-FE-004.1-S1 | D sessions and 12 automated mouse-event cases |
| UI-STORY-001-S1 | E |
| UI-FE-001.1-S1/S2/S3 | E and automated coordinate-routing tests |
| UI-INFRA-001.1-S1 | E |
| UI-STORY-002-S1 | F |
| UI-FE-002.1-S1 | C |
| UI-FE-002.1-S2 | F |
| UI-INFRA-002.1-S1 | F |

Backend and headless infrastructure scenarios are covered
by the existing pytest suite and Docker regression results.

## Application lifecycle

Native close and relaunch verification confirmed that previous
flags were not restored and the new game started with a hidden,
unflagged board.

The standard Docker launcher successfully opened the application
with default dimensions. Closing the window returned control
to the terminal and left no application containers.

## Additional verification evidence

- Component boundaries: [GAME-STORY-005.md](GAME-STORY-005.md).
- Secure Docker deployment: the root README, ADR-002, and
  BOARD-INFRA-001.4 deployment verification.
- Individual story implementation and automated verification:
  corresponding Git commits and story pull requests.

## Integration notes

Story pull requests were developed on dependent branches because
several approved desktop acceptance scenarios require the complete
integrated UI and game functionality.

Deferred desktop checks were performed against the integrated
application. The results recorded here apply to the integrated
commit rather than asserting that every intermediate story branch
was independently playable.

GitHub Actions status and pull request merge status are tracked
separately on GitHub.
