# User Story Inventory — Minesweeper

## Domains and Architectural Responsibilities

The Minesweeper application is organised around three architectural components
established in ADR-001 (docs/architecture/09-architecture-decisions.md) and
constrained by SC-3 (docs/architecture/02-constraints.md). These are component-level
domains derived from the building block view, not formally established
DDD bounded contexts.

| Domain | Component | Architectural Responsibility |
|--------|-----------|------------------------------|
| BOARD | Board Management | Holds the grid of cells, records mine positions, and calculates the adjacent mine count for every safe cell. Implements the Coding Dojo Minesweeper kata algorithm. No dependency on Game Logic or the UI. |
| GAME | Game Logic | Processes player actions (reveal, flag, new game), applies game rules (cascade reveal, win/loss detection), and maintains the current game state (IN_PROGRESS, WON, LOST). Depends on Board Management. |
| UI | User Interface | Renders the current board state using Tkinter and translates mouse events into calls to Game Logic. Contains no game rules. The only component with a Tkinter dependency. |

Dependency direction: UI → Game Logic → Board Management (strict, one-way).

### Relevant DDD-Adjacent Concepts

These concepts are supported by the architecture but are not part of a
formally specified DDD model.

| Concept | Architectural Mapping |
|---------|-----------------------|
| Board (aggregate) | Owned by Board Management; holds Cell entities, mine positions and adjacent counts. |
| Cell (entity) | A single grid position with state: hidden, revealed or flagged; mine or safe. |
| GameState (value object) | IN_PROGRESS, WON or LOST; owned by Game Logic. |
| Game Logic (application service) | Applies rules over the Board aggregate in response to player actions. |

---

## Prioritized Story Inventory

### Core Stories (3 of 10 — 30%)

| ID | Title | Domain | Priority | Implementation Dependencies | Architecture References | Bundle Status | Implementation Progress |
|----|-------|--------|----------|--------------|------------------------|---------------|-------------------------|
| BOARD-STORY-001 | Mine placement and adjacent mine count calculation | BOARD | Core | None | Ch.1 FG-5, Ch.2 SC-1 TC-4, Ch.4 The Kata as the Core, Ch.5 Board Management, Ch.8 Testing, Ch.10 QT-1 QT-2 QR-3 | ✅ Approved | Complete (implemented or verified; PR #12) |
| GAME-STORY-001 | New game initialisation and restart | GAME | Core | BOARD-STORY-001 | Ch.1 FG-1 FG-8, Ch.6 Scenario 1, Ch.8 Configuration, Ch.10 QU-1 QU-4 | ✅ Approved | Complete (implemented or verified; PR #20) |
| GAME-STORY-002 | Cell reveal, cascade, win and loss detection | GAME | Core | BOARD-STORY-001, GAME-STORY-001 | Ch.1 FG-2 FG-3 FG-5 FG-6 FG-7, Ch.6 Scenarios 2 & 3, Ch.10 QU-2 QU-3 QR-1 QR-3 QR-4 | ✅ Approved | Complete (implemented or verified; PR #22) |

### Supporting Stories (7 of 10)

| ID | Title | Domain | Priority | Implementation Dependencies | Architecture References | Bundle Status | Implementation Progress |
|----|-------|--------|----------|--------------|------------------------|---------------|-------------------------|
| BOARD-STORY-002 | Cell state management | BOARD | Supporting | BOARD-STORY-001 | Ch.5 Board Management, Ch.8 Separation of Concerns, Ch.12 Cell Flag | ✅ Approved | Complete (implemented or verified; PR #18) |
| BOARD-STORY-003 | Board coordinate and bounds validation | BOARD | Supporting | BOARD-STORY-001 | Ch.5 Board Management, Ch.8 Error Handling | ✅ Approved | Complete (implemented or verified; PR #19) |
| GAME-STORY-003 | Cell flagging and unflagging | GAME | Supporting | BOARD-STORY-002, GAME-STORY-001 | Ch.1 FG-4, Ch.6 Scenario 4, Ch.10 QU-5, diagrams/seq-flag-cell.puml | ✅ Approved | Complete (implemented or verified; PR #24) |
| GAME-STORY-004 | Post-game input rejection | GAME | Supporting | GAME-STORY-002 | Ch.8 Input Validation, Ch.10 QR-2 | ✅ Approved | Complete (implemented or verified; PR #26) |
| GAME-STORY-005 | Component boundary protection | GAME | Supporting | BOARD-STORY-001, GAME-STORY-001 | Ch.2 TC-4, Ch.8 Separation of Concerns, Ch.10 QM-4, Ch.11 R-1 | ✅ Approved | Complete (implemented or verified; PR #28) |
| UI-STORY-001 | Board display and player input handling | UI | Supporting | GAME-STORY-001, GAME-STORY-002 | Ch.5 User Interface, Ch.6 all scenarios, Ch.10 QU-1 QU-2 QU-3 QU-4 QU-5 | ✅ Approved | Complete (implemented or verified; PR #30) |
| UI-STORY-002 | Visual representation of cell states | UI | Supporting | UI-STORY-001 | Ch.5 User Interface, Ch.10 QU-2 QU-3 QU-5, Ch.12 Cell | ✅ Approved | Complete (implemented or verified; PR #32) |

---

### Optional Bonus Stories (issue #40)

These two stories extend the completed Module 6 project.
They are excluded from the original ten-story requirement
coverage and Pareto analysis.

Original story completion is documented in
[Module 6 Final Report](../verification/MODULE-6-FINAL-REPORT.md).

| ID | Title | Domain | Priority | Implementation Dependencies | Architecture References | Bundle Status | Implementation Progress |
|----|-------|--------|----------|-----------------------------|------------------------|---------------|-------------------------|
| GAME-STORY-006 | Flag count tracking | GAME | Bonus | GAME-STORY-001, GAME-STORY-003 | Ch.5 Game Logic, Ch.8 Testing | Defined | Complete (implemented and verified; issue #40) |
| GAME-STORY-007 | Remaining safe cell count | GAME | Bonus | GAME-STORY-001, GAME-STORY-002 | Ch.5 Game Logic, Ch.8 Testing | Defined | Complete (implemented and verified; issue #40) |

---

## Pareto Analysis and Prioritization Rationale

### Methodology

Stories were evaluated on their contribution to the system's primary purpose
(a playable Minesweeper game), user value, essential functional goals,
critical quality requirements and story dependencies. The three stories that
together enable a runnable game with correct board calculations, initialisation
and core gameplay are classified as Core.

### Core Story Justification

**BOARD-STORY-001** is the foundation of the entire system. The kata algorithm
— mine placement and adjacent count calculation — is the stated starting point
of the project (docs/architecture/02-constraints.md — SC-1) and is required by
every other story. Without a correctly initialised board, no gameplay is
possible.

**GAME-STORY-001** delivers the game initialisation and restart capability
required before any player interaction can occur (FG-1, FG-8). It is a
direct dependency of GAME-STORY-002.

**GAME-STORY-002** covers the main gameplay loop: cell reveal, cascade reveal,
win detection and loss detection (FG-2, FG-3, FG-5, FG-6, FG-7). Together
with the two preceding core stories, it makes the application functionally
playable.

### Pareto Deviation

The actual core proportion is 30% (3 of 10 stories), exceeding the
approximate 20% Pareto guideline. This deviation is intentional: the three
core stories are tightly coupled by dependency, and splitting or merging
them to reach exactly 20% would either combine unrelated responsibilities
or separate a single cohesive function. The 30% figure reflects the minimum
set of stories that delivers a runnable, correct and playable game.

The seven supporting stories are not optional. They cover flagging, coordinate
validation, cell state management, post-game behaviour, component integrity
and the full UI rendering pipeline. They are required for a complete and
correct system.

### Planned Requirement Coverage

The table below maps functional goals and quality requirements to the
stories planned to cover them. This reflects planned coverage based on
the approved story inventory, not actual test or scenario coverage.
Actual coverage is established only when story bundles are generated and
their tests implemented.

| Requirement | Planned Stories |
|-------------|----------------|
| FG-1 Display grid | GAME-STORY-001, UI-STORY-001, UI-STORY-002 |
| FG-2 Reveal cell | GAME-STORY-002, UI-STORY-001 |
| FG-3 Cascade reveal | GAME-STORY-002 |
| FG-4 Flag cell | GAME-STORY-003, UI-STORY-001 |
| FG-5 Adjacent mine count | BOARD-STORY-001, GAME-STORY-002, UI-STORY-002 |
| FG-6 Loss on mine reveal | GAME-STORY-002 |
| FG-7 Win on all safe cells revealed | GAME-STORY-002 |
| FG-8 New game after win/loss | GAME-STORY-001 |
| QT-1 Headless test execution | BOARD-STORY-001, GAME-STORY-001, GAME-STORY-002 |
| QT-2 Fixed-grid unit tests | BOARD-STORY-001 |
| QT-3 Cascade reveal testable headlessly | GAME-STORY-002 |
| QT-4 New rule verifiable in isolation | GAME-STORY-005 |
| QM-1–QM-4 Maintainability | GAME-STORY-005, BOARD-STORY-003 |
| QU-1 Grid displayed within two seconds | GAME-STORY-001, UI-STORY-001 |
| QU-2 Reveal with no perceptible delay | GAME-STORY-002, UI-STORY-001 |
| QU-3 Mine reveal shows game-over | GAME-STORY-002, UI-STORY-001 |
| QU-4 New game accessible from window | GAME-STORY-001, UI-STORY-001 |
| QU-5 Flag placed or removed immediately | GAME-STORY-003, UI-STORY-001 |
| QR-1 Full-session reliability | Direct: `GAME-STORY-002-S6` (independent win and loss sessions). Indirect: isolated gameplay, post-game rejection (`GAME-STORY-004`), and bounds validation (`BOARD-STORY-003`). |
| QR-2 Revealed-cell and post-game input ignored | Active-game revealed-cell clicks: `UI-STORY-001` (left-click) and `GAME-STORY-003` (right-click). Post-game board input: `GAME-STORY-004`. |
| QR-3 Adjacent counts correct | BOARD-STORY-001 |
| QR-4 Win condition correct | GAME-STORY-002 |
| R-1 Boundary erosion risk | GAME-STORY-005 |
| R-4 Grid parameter validation | Conditional risk outside the approved fixed-default scope. If player-supplied setup parameters are introduced, Game Logic validates them before calling Board Management. Cell-coordinate bounds are separate. |
| SC-1 Kata algorithm | BOARD-STORY-001 |
| TC-4 No Tkinter in logic components | BOARD-STORY-001, GAME-STORY-005 |

---

## Progress Tracking

| Metric | Value |
|--------|-------|
| Total original stories | 10 |
| Core stories | 3 |
| Supporting stories | 7 |
| Actual core proportion | 30% (3/10) |
| Approved original story bundles | 10 / 10 |
| Approved core bundles | 3 / 3 |
| Approved supporting bundles | 7 / 7 |
| Core requirements approval | 100% |
| Overall requirements approval | 100% |

> **Note:** These figures reflect requirements documentation progress only,
> not implementation progress. A bundle is approved when its story, sub-stories
> and scenarios have been reviewed and explicitly approved.

### Module 6 INFRA review and verification

All 10 approved bundles were reviewed. Seven bundles received INFRA or
verification updates. `BOARD-STORY-002`, `BOARD-STORY-003`, and
`GAME-STORY-005` required no changes.

- **Headless Docker and CI:** `BOARD-INFRA-001.1` in [board.md](board.md)
  remains the shared build-and-test path: `docker build -t kata-tests .`,
  `docker run --rm kata-tests`, and GitHub Actions. This path uses no display.
- **Containerized desktop:** `BOARD-INFRA-001.4` in [board.md](board.md)
  defines the shared deployment of the playable Tkinter application on the
  Ubuntu/XWayland verification target under ADR-002. `BOARD-INFRA-001.4-S1`
  through `BOARD-INFRA-001.4-S4` are approved requirements, all **not implemented
  and not verified**. The image build is a scriptable check; the window,
  input, shutdown, and display-access checks require manual verification on
  the target desktop, supplemented by container inspection. The affected
  Game and UI containerized checks are pending.
- **Native desktop:** Native Python/Tkinter execution remains available, with
  manual verification tracked separately from the containerized and headless
  checks. Existing Module 5 evidence and pending checks are recorded below.

### Module 5 verification: BOARD-STORY-001

- **Automated:** [`test_board.py`](../../tests/test_board.py) and
  [`test_board_story.py`](../../tests/test_board_story.py) cover the BE criteria
  and all four original scenarios at Board level. The full suite passed locally
  and in Docker. The infrastructure tests check in-memory state and diagnostics;
  the restart test exercises separate Python processes, not the desktop app.
- **CI:** The [published PR checks](https://github.com/marija072/agentic-sdlc-marija-poznic/pull/12/checks)
  passed at `9b23695`. The four local story-level test commits through `2196ebe`
  have not run in GitHub Actions yet.
- **Manual desktop verification pending:** Confirm that the application
  starts and displays the correct board for `BOARD-STORY-001-S1`–`S4`, and
  that a desktop relaunch starts with a fresh board without persisted Board
  data (`BOARD-INFRA-001.2-S2`). These checks require integrated Game Logic
  and Tkinter; the automated Board checks do not replace them.

---

## Approved Bundle Links

| Story | Domain File |
|-------|-------------|
| GAME-STORY-001 | [docs/user-stories/game.md](game.md) |
| BOARD-STORY-001 | [docs/user-stories/board.md](board.md) |
| GAME-STORY-002 | [docs/user-stories/game.md](game.md) |
| BOARD-STORY-002 | [docs/user-stories/board.md](board.md) |
| BOARD-STORY-003 | [docs/user-stories/board.md](board.md) |
| GAME-STORY-003 | [docs/user-stories/game.md](game.md) |
| GAME-STORY-004 | [docs/user-stories/game.md](game.md) |
| GAME-STORY-005 | [docs/user-stories/game.md](game.md) |
| UI-STORY-001 | [docs/user-stories/ui.md](ui.md) |
| UI-STORY-002 | [docs/user-stories/ui.md](ui.md) |

---

## Bonus Bundle Links

| Story | Domain File |
|-------|-------------|
| GAME-STORY-006 | [game.md](game.md) |
| GAME-STORY-007 | [game.md](game.md) |

---

## Story Dependencies

![Story Dependencies](diagrams/story-dependencies.svg)

Arrows point from an implementation prerequisite to the story that depends on it.
These are distinct from the architectural component dependencies
(Board Management ← Game Logic ← UI).

**Verification prerequisites (not implementation edges):**
- `BOARD-STORY-003` uses operations from `BOARD-STORY-002` for its mutation checks.
- `UI-STORY-001` uses the flag action from `GAME-STORY-003` for its mixed-input check.
- `GAME-STORY-002-S6` uses the integrated desktop UI from `UI-STORY-001` for the QR-1 check.
